import bpy,numpy as np,pickle
bpy.ops.wm.open_mainfile(filepath='base_stand.blend'); pickle.dump({o.name:np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in bpy.data.objects if o.type=='MESH' and (o.name=='HeadMerged' or 'trapezius' in o.name)},open('/tmp/rest.pkl','wb'))
