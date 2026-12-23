# v7 passes: the locked v5 body with hair and shorts taken off (both are hand-drawn in v7), plus tighter normals for muscle-shaped shadows
import bpy,math,os,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='model_v5.blend'); sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name.startswith(('Lock','Cap','Shorts')): bpy.data.objects.remove(o)
fo=bpy.data.objects['Skin']; fo.vertex_groups.clear()
def nrm(it):
    s=bpy.data.objects.new('t',fo.data.copy()); sc.collection.objects.link(s); m=s.modifiers.new('s','SMOOTH'); m.factor=.6; m.iterations=it; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(s.evaluated_get(bpy.context.evaluated_depsgraph_get())); N=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',N); bpy.data.objects.remove(s); return N
def attr(me,n,v): a=me.attributes.new(n,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v)
attr(fo.data,'n40',nrm(45)); attr(fo.data,'n10',nrm(12))
def emit(name,src):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0])
    if src=='pos': s=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    else: a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=src; s=a.outputs['Fac' if src=='idv' else 'Vector']
    nt.links.new(s,e.inputs[0]); return m
MT={k:emit('F'+k,k) for k in('idv','nsv','n40','n10','pos')}; RW,RH,H=1500,3000,1.90; cam=sc.camera
MS=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]; print([o.name for o in MS]); sc.cycles.samples=1
for v in('front','34','side','back'):
    az=math.radians({'front':0,'34':35,'side':90,'back':180}[v]); D=Vector((math.sin(az),-math.cos(az),0)); cam.location=Vector((0,0,.895))+D*4; cam.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler(); out={}
    for k in MT:
        for o in MS: o.data.materials.clear(); o.data.materials.append(MT[k]); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
        sc.render.filepath='/tmp/v7_%s.exr'%k; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; a=np.empty(RW*RH*4,np.float32); im.pixels.foreach_get(a); a=np.flipud(a.reshape(RH,RW,4))
        out[k]=a[...,0].copy() if k=='idv' else a[...,:3].copy(); 
        if k=='idv': out['a']=a[...,3].copy()
        bpy.data.images.remove(im)
    np.savez('/tmp/v7_%s.npz'%v,D=np.array(D),rt=np.array((math.cos(az),math.sin(az),0.)),H=H,**out); print(v)
