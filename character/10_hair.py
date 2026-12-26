# his original messy hair, kept as it is; only strands that float free of the rest are joined up or removed. python3 10_hair.py (safe to run again)
import bpy,bmesh,numpy as np
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); H=bpy.data.objects['Hair']
with bpy.data.libraries.load('golden_guy_v1.blend') as (a,b): b.objects=['Hair']
o=b.objects[0]; me=o.data.copy(); V=np.array([v.co for v in me.vertices]); E=np.array([e.vertices for e in me.edges])
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
lab=cc(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),)*2))[1]; n=lab.max()+1; print('pieces',n)
from mathutils.bvhtree import BVHTree; from mathutils import Vector
B=bpy.data.objects['Body']; bv=[v.co for v in B.data.vertices]; T=BVHTree.FromPolygons(bv,[list(p.vertices) for p in B.data.polygons if bv[p.vertices[0]].z>1.50]); dv=np.zeros_like(V)
for i,p in enumerate(V):                                              # a strand that dips into the skin comes back up to lie on top of it
    if p[1]>-.02 or p[2]<1.55: continue
    q,nn,_,_=T.find_nearest(Vector(p)); d=(Vector(p)-q).dot(nn)
    if d<.0035: dv[i]=np.array(nn)*(.0035-d)
W=np.linalg.norm(dv,axis=1)>0; print('points lifted',W.sum(),'most mm',np.linalg.norm(dv,axis=1).max()*1000)
A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),)*2).tocsr(); dg=np.maximum(np.asarray(A.sum(1)),1)
for _ in range(3): dv=np.where(W[:,None],dv,np.asarray(A@dv)/dg)       # neighbours follow, so strands bend instead of kinking
V+=dv; me.vertices.foreach_set('co',V.ravel()); me.update(); mt=H.data.materials[0]; H.vertex_groups.clear(); H.data=me; me.materials.clear(); me.materials.append(mt); g=H.vertex_groups.new(name='head'); g.add(list(range(len(V))),1.,'REPLACE'); bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
