import bpy, mathutils, math
bpy.ops.wm.read_factory_settings(use_empty=True)
import os; bpy.ops.import_scene.gltf(filepath=os.environ.get('ECORCHE_GLB', os.path.join(os.getcwd().split('/pipeline')[0], 'model', 'ecorche.glb')))
for ob in list(bpy.data.objects):
    if ob.type=='MESH' and 'deep' in str(ob.get('layer','')).lower(): bpy.data.objects.remove(ob)
# ---- shorts: lofted from body cross-sections
import numpy as np
from scipy.spatial import ConvexHull
SH_TOP=0.975; SH_BOT=0.665; ZC=0.83; OFF=0.010
pts=[]
for ob in [o for o in bpy.data.objects if o.type=='MESH']:
    mw=ob.matrix_world; P=[mw@mathutils.Vector(c) for c in ob.bound_box]
    if max(p.z for p in P)<SH_BOT-0.02 or min(p.z for p in P)>SH_TOP+0.02: continue
    if abs(sum(p.x for p in P)/8)>0.195: continue
    co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(mw); co=co@M[:3,:3].T+M[:3,3]
    pts.append(co[(co[:,2]>SH_BOT-0.03)&(co[:,2]<SH_TOP+0.03)])
pts=np.vstack(pts)
N=144
def ring(sel,z,ctr=None,off=None):
    q=pts[sel&(np.abs(pts[:,2]-z)<0.012)][:,:2]
    if len(q)<10: return None
    h=ConvexHull(q); poly=q[h.vertices]
    c=poly.mean(0) if ctr is None else ctr
    out=[]
    for k in range(N):
        a=2*math.pi*k/N; d=np.array([math.cos(a),math.sin(a)])
        best=0
        for i in range(len(poly)):
            p1=poly[i]-c; p2=poly[(i+1)%len(poly)]-c; e=p2-p1
            den=d[0]*(-e[1])-d[1]*(-e[0])
            if abs(den)<1e-12: continue
            t=(p1[0]*(-e[1])-p1[1]*(-e[0]))/den; u=(d[0]*p1[1]-d[1]*p1[0])/den
            if t>0 and -1e-9<=u<=1+1e-9: best=max(best,t)
        r=best+(OFF if off is None else off)
        out.append((c[0]+d[0]*r,c[1]+d[1]*r,z))
    return out
def tube(sel,z0,z1,off=None):
    rings=[r for r in (ring(sel,z,off=off) for z in np.arange(z0,z1+1e-6,0.005)) if r]
    vs=[v for r in rings for v in r]; fs=[]
    for j in range(len(rings)-1):
        for k in range(N): fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    return vs,fs
allsel=np.ones(len(pts),bool)
parts=[tube(allsel,ZC-0.045,SH_TOP),tube(pts[:,0]<0,SH_BOT,ZC),tube(pts[:,0]>0,SH_BOT,ZC)]
V=[];F=[]
for vs,fs in parts:
    o=len(V); V+=vs; F+=[tuple(i+o for i in f) for f in fs]

import numpy as np
for z in (0.85,0.878,0.9):
    r=np.array(ring(allsel,z)); sl=pts[np.abs(pts[:,2]-z)<0.004]
    print(z,'ring ymax',r[:,1].max(),'pts ymax',sl[:,1].max(),'ring xmax',r[:,0].max(),'pts xmax',sl[:,0].max())
