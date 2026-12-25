# bake the jaw and chin into the model files themselves (run once on a fresh build8/bind8 result)
import bpy,numpy as np,chin9; from pose8 import Rig,HERE; from scipy.spatial import cKDTree
z=dict(np.load(HERE+'/body8.npz'))
if 'chin' in z: raise SystemExit('already baked')
r=Rig(); N=chin9.shape(r); d=N-r.V; print('moved',(np.linalg.norm(d,axis=1)>1e-4).sum(),'max mm',1e3*np.abs(d).max(0))
bpy.ops.wm.open_mainfile(filepath=HERE+'/body8.blend')
for n in('Body','BodyLow'):
    o=bpy.data.objects.get(n)
    if o is None: continue
    m=o.data; assert m.shape_keys is None; c=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); D,i=cKDTree(r.V).query(c,k=1); print(n,len(c),'match mm',1e3*D.max()); m.vertices.foreach_set('co',(c+d[i]).astype(np.float32).ravel()); m.update()
bpy.ops.wm.save_mainfile(filepath=HERE+'/body8.blend'); z['V']=N.astype(z['V'].dtype); z['chin']=np.array(1); np.savez(HERE+'/body8.npz',**z)
