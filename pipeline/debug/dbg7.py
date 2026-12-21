import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
for z0 in (1.42,1.48,1.54):
  ys=[];xs=[]
  for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    nm=ob.get('name',ob.name).lower()
    if 'deep' in str(ob.get('layer','')).lower(): continue
    M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); w=co@M[:3,:3].T+M[:3,3]
    s=w[(np.abs(w[:,2]-z0)<0.01)&(np.abs(w[:,0])<0.07)]
    if len(s): ys.append((s[:,1].min(),nm[:30]))
  ys.sort(); print(z0, [(round(a,3),b) for a,b in ys[:4]])
