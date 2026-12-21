import bpy, mathutils, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    mw=ob.matrix_world; P=[mw@mathutils.Vector(c) for c in ob.bound_box]
    co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(mw); co=co@M[:3,:3].T+M[:3,3]
    s=co[(co[:,2]>0.85)&(co[:,2]<0.95)]
    if len(s) and np.abs(s[:,0]).max()>0.2:
        print(ob.name, round(sum(p.x for p in P)/8,3), round(np.abs(s[:,0]).max(),3), [round(x,3) for x in (min(p.x for p in P),max(p.x for p in P))])
