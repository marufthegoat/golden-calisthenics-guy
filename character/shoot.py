# python3 shoot.py name POSE "{'az':30,...}"   -> name.png, name_id.png, name_n.png for the inker.  Standing views: python3 shoot.py name REST 0|35|90|180
import bpy,sys,json,math,numpy as np
from mathutils import Matrix,Vector
exec(open('/home/claude/yt/b3d/poses.py').read()); REST={}
out,P,cam_=sys.argv[1],eval(sys.argv[2]),eval(sys.argv[3]); bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('BLEND','golden_guy.blend')); sc=bpy.context.scene; R=bpy.data.objects['Rig']; pb=R.pose.bones
import os; ARM=[float(q) for q in os.environ.get('ARM','1,1,1,1').split(',')]      # thickness of the left arm: upper arm, elbow, forearm belly, wrist (1 = as built)
if ARM!=[1,1,1,1]:
    B_=bpy.data.objects['Body']; gi={g.index:g.name for g in B_.vertex_groups}; V=np.array([v.co for v in B_.data.vertices]); hd=lambda n:np.array(R.data.bones[n].head_local); p0,p1,p2=hd('Lup'),hd('Llo'),hd('Lhand')
    w_=np.array([[sum(g.weight for g in v.groups if gi[g.group] in S_) for S_ in(('Lup',),('Llo','Ltw1','Ltw2','Ltw3'))] for v in B_.data.vertices]); O_=np.zeros_like(V)
    for k_,(a_,b_,X_,Y_) in enumerate(((p0,p1,[0,.25,.6,1],[1,ARM[0],ARM[0],ARM[1]]),(p1,p2,[0,.12,.40,.68,.95,1.1],[ARM[1],ARM[1]*.55+ARM[2]*.45,ARM[2],(ARM[2]*1.2+ARM[3]*.8)/2,ARM[3],1]))):
        u_=b_-a_; l_=np.linalg.norm(u_); u_=u_/l_; t_=(V-a_)@u_; r_=V-a_-t_[:,None]*u_; O_+=w_[:,k_,None]*r_*(np.interp(t_/l_,X_,Y_)-1)[:,None]
    B_.data.vertices.foreach_set('co',(V+O_).ravel()); B_.data.update()
exec(open('cutarm.py').read())
# poses are plain "turn this joint about x/y/z" lists, straight onto the skeleton
for b in pb:
    if b.name in P and isinstance(P[b.name],list):
        Q=Matrix.Identity(3)
        for ax,d in P[b.name]: Q=Matrix.Rotation(math.radians(d),3,ax.upper())@Q
        L=b.bone.matrix_local.to_3x3(); b.rotation_mode='QUATERNION'; b.rotation_quaternion=(L.inverted()@Q@L).to_quaternion()
for s in 'LR':
    pb[s+'hand']['fist']=1. if s in P.get('_fist','') else float(P.get('_curl'+s,0)); pb[s+'lo']['twist']=float(P.get('_tw'+s,0))
FIST=eval(os.environ.get('FIST','{}'))      # try finger angles without touching the model: {'index':(78,98,62),'thumb1':(x,y,z)}
for k_,v_ in FIST.items():
    for s in 'LR':
        if s in P.get('_fist','') and s in os.environ.get('FISTS','LR'):
            for j_,a_ in ([(k_,v_)] if k_[-1].isdigit() else [(k_+str(q+1),(v_[q],0,0)) for q in range(3)]):
                b_=pb[s+j_]; [b_.driver_remove('rotation_euler',c) for c in range(3)]; b_.rotation_mode='XYZ'; b_.rotation_euler=[math.radians(x*(-1 if s=='R' and c else 1)) for c,x in enumerate(a_)]
HS=float(os.environ.get('HS','1')); pb['Lhand'].scale=(1,HS,1)      # shorter palm
R.update_tag(); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
vs=[]
for n in('Body','Hair'):
    e=bpy.data.objects[n].evaluated_get(dg); m=e.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); vs.append(c.reshape(-1,3)); e.to_mesh_clear()
vs=np.vstack(vs); mn,mx=vs.min(0),vs.max(0); co=sc.camera; cam=co.data
if isinstance(cam_,(int,float)):
    a=math.radians(cam_); co.location=(3*math.sin(a),.0205-3*math.cos(a)-.041,.8696); co.rotation_euler=(math.radians(90),0,a); cam.type='ORTHO'; sc.render.resolution_x,sc.render.resolution_y=1700,3400
else:
    C=cam_; cam.type='PERSP'; cam.lens=C.get('lens',50); az,el=math.radians(C['az']),math.radians(C['el']); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); ctr=Vector((mn+mx)/2)+Vector(C.get('off',(0,0,0))); q=(-d).to_track_quat('-Z','Y'); W=np.array(q.to_matrix()); sc.render.resolution_x,sc.render.resolution_y=C.get('res',(2200,2600)); cam.sensor_width=36; cam.sensor_fit='AUTO'
    L=(vs-np.array(ctr))@W; big=max(sc.render.resolution_x,sc.render.resolution_y); tx,ty=[18/cam.lens*r/big for r in(sc.render.resolution_x,sc.render.resolution_y)]; dist=max((np.abs(L[:,0])/tx+L[:,2]).max(),(np.abs(L[:,1])/ty+L[:,2]).max())*1.06/C.get('zoom',1); co.location=ctr+d*dist; co.rotation_euler=q.to_euler(); cam.clip_end=100; cam.clip_start=.01
a_=math.radians(cam_ if isinstance(cam_,(int,float)) else cam_['az'])*(1 if isinstance(cam_,(int,float)) else .8)      # the light travels with the camera, so no view goes dark
for m in bpy.data.materials:
    for n in(m.node_tree.nodes if m.node_tree else []):
        if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='DOT_PRODUCT' and not n.inputs[1].is_linked: n.inputs[1].default_value=Matrix.Rotation(a_,3,'Z')@Vector(n.inputs[1].default_value)
if isinstance(cam_,dict) and 'pos' in cam_:                                      # free camera for thumbnails: stand here, look there
    cam.type='PERSP'; cam.lens=cam_['lens']; cam.sensor_width=36; cam.sensor_fit='HORIZONTAL'; co.location=cam_['pos']; q=(Vector(cam_['look'])-Vector(cam_['pos'])).to_track_quat('-Z','Y'); co.rotation_euler=(q.to_matrix()@Matrix.Rotation(math.radians(cam_.get('roll',0)),3,'Z')).to_euler(); cam.clip_start=.01; cam.clip_end=100; sc.render.resolution_x,sc.render.resolution_y=cam_['res']
if isinstance(cam_,dict) and 'pos' in cam_:
    from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); J_={b.name:[wc(sc,co,b.head)[0]*cam_['res'][0],(1-wc(sc,co,b.head)[1])*cam_['res'][1]] for b in pb}
    hw_=lambda n:R.matrix_world@pb[n].head; prj=lambda v:[wc(sc,co,Vector(v))[0]*cam_['res'][0],(1-wc(sc,co,Vector(v))[1])*cam_['res'][1]]
    ax_=(hw_('Lindex1')-hw_('Llittle1')).normalized(); gc_=sum((hw_('L'+f+k) for f in('index','middle','ring','little') for k in '123'),Vector())/12; e1_=ax_.orthogonal().normalized(); e2_=ax_.cross(e1_)      # what the left fist holds: circles along the handle, for drawing a dumbbell
    J_['_grip']={'%d'%d:{'%d'%r_:[prj(gc_+ax_*(d/1000)+(e1_*math.cos(t*math.pi/36)+e2_*math.sin(t*math.pi/36))*(r_/1000)) for t in range(72)] for r_ in(14,22,60,70,82,92)} for d in(-150,-140,-130,-120,-110,-100,-90,-80,-70,-60,-50,50,60,70,80,90,100,110,120,130,140,150)}; J_['_near']=(co.location-gc_).dot(ax_)
    json.dump(J_,open(out+'_pts.json','w'))
sc.render.resolution_percentage=int(__import__('os').environ.get('HALF','100')); sc.render.film_transparent=False; sc.cycles.samples=16
def go(f): sc.render.filepath=out+f; bpy.ops.render.render(write_still=True)
import os; out=os.path.abspath(out)
if os.environ.get('CLAY'):                                                       # plain grey clay with a soft light, for checking shapes
    m_=bpy.data.materials.new('clay'); m_.use_nodes=True; t_=m_.node_tree; t_.nodes.clear(); o_=t_.nodes.new('ShaderNodeOutputMaterial'); d_=t_.nodes.new('ShaderNodeBsdfDiffuse'); d_.inputs[0].default_value=(.55,.55,.6,1); t_.links.new(d_.outputs[0],o_.inputs[0])
    for q_ in('Body','Shorts','Hair'): O_=bpy.data.objects[q_]; O_.data.materials.clear(); O_.data.materials.append(m_); O_.data.polygons.foreach_set('material_index',np.zeros(len(O_.data.polygons),np.int32))
    l_=bpy.data.lights.new('k','SUN'); l_.energy=1.9; l_.angle=.3; k_=bpy.data.objects.new('k',l_); k_.rotation_euler=(co.matrix_world.to_3x3()@Vector((-.6,.7,.6)) if False else Vector((co.matrix_world.to_3x3()@Vector((-.7,.6,.6)))[:])).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(k_); sc.cycles.samples=12; sc.view_settings.view_transform='Standard'
go('.png')
if os.environ.get('QUICK'): raise SystemExit
def emit(n,c=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0])
    if c is not None: e.inputs[0].default_value=(*[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c],1)
    return m,t,e
B,S,H,E=[bpy.data.objects[n] for n in('Body','Shorts','Hair','Eyes')]; names=list(B['muscles']); at=np.empty(len(B.data.polygons),np.int32); B.data.attributes['muscle'].data.foreach_get('value',at); ids=names+['Shorts','Waistband','Hair','EyeL','HairB','HairC','HairHi']; json.dump(ids,open(out+'_ids.json','w'))
mk=lambda i:emit('i%d'%i,[((((i>>k)&31)*8+4)/255) for k in(0,5,10)])[0]
mats=[mk(i+1) for i in range(len(ids))]; n=len(names)
B.data.materials.clear(); [B.data.materials.append(m) for m in mats[:n]]; B.data.polygons.foreach_set('material_index',at)
si=np.empty(len(S.data.polygons),np.int32); S.data.polygons.foreach_get('material_index',si); S.data.materials.clear(); [S.data.materials.append(m) for m in mats[n:n+2]]; S.data.polygons.foreach_set('material_index',si)
for o,m in((H,mats[n+2]),(E,mats[n+3])): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
if 'hl' in H.data.attributes:                                                     # fringe and back strands get their own colours, so gaps between them can be drawn
    hv=np.empty(len(H.data.polygons),np.int32); H.data.attributes['hl'].data.foreach_get('value',hv); [H.data.materials.append(m) for m in mats[n+4:n+7]]; H.data.polygons.foreach_set('material_index',hv)
if sc.world and sc.world.node_tree: sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.cycles.samples=1; sc.cycles.filter_width=.01; sc.cycles.max_bounces=0; sc.view_settings.view_transform='Standard'; go('_id.png')
m,t,e=emit('nrm'); g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
for o in(B,S,H,E): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
sc.view_settings.view_transform='Raw'; sc.cycles.samples=8; sc.cycles.filter_width=1.; go('_n.png')
if 'shine' in H.data.attributes:                                                 # streaks of light that belong to the strands
    m,t,e=emit('shn'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='shine'; t.links.new(a.outputs['Color'],e.inputs[0]); k,_,_=emit('blk',(0,0,0))
    for o in(B,S,H,E): o.data.materials.clear(); o.data.materials.append(m if o is H else k)
    go('_h.png')
print('shot',out)
