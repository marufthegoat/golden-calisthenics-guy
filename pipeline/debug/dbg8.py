import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
pts=[]
for ob in bpy.data.objects:
    if ob.type!='MESH' or 'deep' in str(ob.get('layer','')).lower(): continue
    M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); pts.append(co@M[:3,:3].T+M[:3,3])
P=np.vstack(pts)
for z in (1.38,1.42,1.46,1.50,1.53):
    s=P[(np.abs(P[:,2]-z)<0.006)&(np.abs(P[:,0])<0.03)]
    print(z,'front y',round(s[:,1].min(),3),'back y',round(s[:,1].max(),3))
