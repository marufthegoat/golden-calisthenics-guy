import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
bpy.context.view_layer.update()
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.get('name',ob.name)=='Left gluteus maximus':
        M=np.array(ob.matrix_world)
        co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        w=co@M[:3,:3].T+M[:3,3]
        s=w[(np.abs(w[:,2]-0.88)<0.01)]
        print('slab n',len(s),'y range',s[:,1].min(),s[:,1].max(),'x range',s[:,0].min(),s[:,0].max())
        print('all y range',w[:,1].min(),w[:,1].max())
