# rig weights with blender-skills (bind_mesh, rig_check, stress_poses) on a light copy, then carried to the full mesh
import bpy,sys,json,os,numpy as np
from scipy.spatial import cKDTree
K='/tmp/dl/blender-skills/skills/blender-character-rigging/scripts'; sys.path.insert(0,K); import bind_mesh,rig_check,stress_poses
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('body8.blend')); 
def show(n,r): print('##',n,json.dumps(r,default=str)[:900])
show('bind',bind_mesh.run(armature='Rig',meshes=['BodyLow'],limit=4)); show('check',rig_check.run(armature='Rig',meshes=['BodyLow']))
lo=bpy.data.objects['BodyLow']; o=bpy.data.objects['Body']; rg=bpy.data.objects['Rig']; B=[b.name for b in rg.data.bones]
def co(m): a=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
W=np.zeros((len(lo.data.vertices),len(B))); gi={g.index:B.index(g.name) for g in lo.vertex_groups if g.name in B}
for v in lo.data.vertices:
    for g in v.groups:
        if g.group in gi: W[v.index,gi[g.group]]=g.weight
VL=co(lo.data); V=co(o.data); d,i=cKDTree(VL).query(V,k=8); w=1/(d+1e-3)**2; w/=w.sum(1,keepdims=True); Wd=(W[i]*w[...,None]).sum(1); np.savez('weights8.npz',W=Wd.astype(np.float32),names=B); print('bones',B); print('mean weight',dict(zip(B,Wd.mean(0).round(3))))
r=stress_poses.run(armature='Rig'); show('stress',r)
sc=bpy.context.scene; o.hide_render=True; from mathutils import Vector
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.type='ORTHO'; cd.ortho_scale=1.5; cam.location=(1.7,-2.5,1.4); cam.rotation_euler=(Vector((0,0,1.35))-cam.location).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('s','SUN'); l.energy=3; lx=bpy.data.objects.new('s',l); sc.collection.objects.link(lx); lx.rotation_euler=(.8,-.5,0); w_=bpy.data.worlds.new('w'); sc.world=w_; w_.use_nodes=True; w_.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.render.resolution_x=sc.render.resolution_y=400; import cv2; T=[]
for f in(1,10,20,50): sc.frame_set(f); sc.render.filepath='/tmp/pv.png'; bpy.ops.render.render(write_still=True); T.append(cv2.imread('/tmp/pv.png'))
cv2.imwrite('/tmp/z.png',np.hstack(T))
