# takes the skin off the left forearm (between the two fractions of its length), so the muscle can replace it. exec'd after the blend is open: needs bpy, R, np
import bmesh
def cutarm(a0,a1):
    B_=bpy.data.objects['Body']; gi={g.index for g in B_.vertex_groups if g.name in('Llo','Ltw1','Ltw2','Ltw3','Lhand')}; gu={g.index for g in B_.vertex_groups if g.name in('Lup','Llo','Ltw1','Ltw2','Ltw3','Lhand')}; p0,p1=[np.array(R.data.bones[n].head_local) for n in('Llo','Lhand')]; u_=p1-p0; l_=np.linalg.norm(u_); u_/=l_
    bm=bmesh.new(); bm.from_mesh(B_.data); d=bm.verts.layers.deform.active; kill=set()
    for v in bm.verts:
        t=(np.array(v.co)-p0)@u_/l_
        if a0<t<a1 and sum(w for g,w in v[d].items() if g in gu)>.6: kill.add(v)
    fs=[f for f in bm.faces if all(v in kill for v in f.verts)]; bmesh.ops.delete(bm,geom=fs,context='FACES'); bm.to_mesh(B_.data); bm.free(); B_.data.update(); print('forearm faces removed',len(fs))
if os.environ.get('CUTARM'): cutarm(*[float(q) for q in os.environ['CUTARM'].split(',')])
