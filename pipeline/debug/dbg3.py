import bpy, mathutils, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
SH_TOP=0.985; SH_BOT=0.64
for ob in [o for o in bpy.data.objects if o.type=='MESH']:
    mw=ob.matrix_world; P=[mw@mathutils.Vector(c) for c in ob.bound_box]
    if max(p.z for p in P)<SH_BOT-0.02 or min(p.z for p in P)>SH_TOP+0.02: continue
    if abs(sum(p.x for p in P)/8)>0.195: continue
    co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(mw); co=co@M[:3,:3].T+M[:3,3]
    s=co[(co[:,2]>SH_BOT)&(co[:,2]<SH_TOP)]
    if len(s) and np.abs(s[:,0]).max()>0.19: print(ob.name, np.abs(s[:,0]).max(), M[:3,:3].diagonal())
