import bpy, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    mw=ob.matrix_world; P=[mw@mathutils.Vector(c) for c in ob.bound_box]
    zs=[p.z for p in P]; xs=[p.x for p in P]
    if max(zs)<0.62 or min(zs)>1.0: continue
    cx=sum(xs)/8
    if abs(cx)>0.195: continue
    if max(abs(x) for x in xs)>0.19: print(round(min(xs),3),round(max(xs),3),round(min(zs),2),round(max(zs),2),ob.get('name',ob.name), ob.get('layer'))
