import bpy, mathutils, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
for ob in bpy.data.objects:
    if ob.type=='MESH' and 'Left gluteus maximus'==ob.get('name',ob.name):
        mw=ob.matrix_world
        co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        M=np.array(mw); w=co@M[:3,:3].T+M[:3,3]
        print('np',w[:,1].max(),w[:,2].min(),w[:,2].max())
        w2=np.array([list(mw@v.co) for v in ob.data.vertices[:2000]])
        print('mu',w2[:,1].max(), M)
        dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); print(len(e.data.vertices),len(ob.data.vertices), ob.modifiers[:])
