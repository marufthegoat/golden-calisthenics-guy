# quick look at the hair from any side, painted: python3 peek.py out.png 0 35 90 180
import bpy,sys,math,numpy as np,cv2,os; sys.path.insert(0,'..'); from hair_shade import *
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); sc=bpy.context.scene; co=sc.camera; O=[bpy.data.objects[n] for n in('Body','Shorts','Hair','Eyes')]
def mat(n,c=None,attr=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0])
    if c is not None: e.inputs[0].default_value=(*c,1)
    if attr: a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr; t.links.new(a.outputs['Color'],e.inputs[0])
    if attr is None and c is None: g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    return m
def use(ms):
    for o,m in zip(O,ms): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); sc.view_settings.view_transform='Raw'; sc.cycles.samples=6; sc.cycles.max_bounces=0; sc.cycles.use_denoising=False; r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1700,3400,100; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.32,.70,1-530/3400,1.; co.data.type='ORTHO'
A=[int(a) for a in sys.argv[2:]]; I=[[],[]]
for p,ms in enumerate(([mat('b',(0,0,.04)),mat('s',(0,0,.04)),mat('h',attr='shine'),mat('e',(1,0,0))],[mat('n')]*4)):
    use(ms)
    for az in A: a=math.radians(az); co.location=(3*math.sin(a),.0205-3*math.cos(a)-.041,.8696); co.rotation_euler=(math.radians(90),0,a); r.filepath='/tmp/pk.png'; bpy.ops.render.render(write_still=True); I[p].append(cv2.imread('/tmp/pk.png')[...,::-1].astype(np.float32)/255)
out=[]; hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
for h,n,az in zip(*I,A):
    a=math.radians(az); nr=(n[...,0]*2-1)*math.cos(a)+(n[...,1]*2-1)*math.sin(a); eye=(h[...,0]>.9)&(h[...,1]<.02)&(h[...,2]<.06); hair=(h[...,2]>.07)&~eye; bodym=(h[...,2]>.01)&~hair&~eye; im=np.full((*nr.shape,3),(232,227,219),np.float32); im[bodym]=(120,160,205); im[bodym]*=(1.05-.25*nr[bodym])[:,None]; L=cv2.GaussianBlur(level(h,nr),(0,0),.8); im[hair]=hx(BASE); im[hair&(L>CUT[0])]=hx(T1); im[hair&(L>CUT[1])]=hx(T2); im[eye]=255; out.append(np.clip(im,0,255).astype(np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out),2)]))
