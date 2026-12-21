import bpy, numpy as np, json
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
def pts(name):
    for ob in bpy.data.objects:
        if ob.type=='MESH' and ob.get('name',ob.name)==name:
            M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); return co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
names=[o.get('name',o.name) for o in bpy.data.objects if o.type=='MESH']
want=['humerus','radius','ulna','femur','tibia','fibula','patella','clavicle','scapula','talus','calcaneus','third metacarpal','third metatarsal','distal phalanx of third finger','hip bone','sacrum','first thoracic','twelfth thoracic','fifth lumbar','atlas','axis','occipital','seventh cervical','sternum','manubrium']
out={}
for n in names:
    if any(w in n.lower() for w in want):
        P=pts(n); out[n]=dict(min=P.min(0).round(4).tolist(),max=P.max(0).round(4).tolist(),zmin=P[P[:,2].argmin()].round(4).tolist(),zmax=P[P[:,2].argmax()].round(4).tolist(),c=P.mean(0).round(4).tolist())
json.dump(out,open('bones.json','w'),indent=0)
print(len(out)); print([n for n in out][:60])
