# real hands: five separate fingers built around the finger bones that are already there. Run once after 8_abs.py (guarded)
import bpy,bmesh,numpy as np
from skimage import measure
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']; R=bpy.data.objects['Rig']; me=B.data
if B.get('hands_done'): raise SystemExit('already done')
J={b.name:(np.array(b.head_local),np.array(b.tail_local)) for b in R.data.bones}; names=[str(q) for q in B['muscles']]; FN=('index','middle','ring','little')
W=J['Lhand'][0]; mid=J['Lmiddle1'][0]; a=(mid-W)/np.linalg.norm(mid-W); l=J['Llittle1'][0]-J['Lindex1'][0]; l-=a*(l@a); l/=np.linalg.norm(l); n=np.cross(a,l); n*=np.sign(n@np.array([0,-1,0]))       # a: down the hand, l: index to little, n: out of the palm
V=np.array([v.co for v in me.vertices]); at=np.empty(len(me.polygons),int); me.attributes['muscle'].data.foreach_get('value',at)
# which old label belongs to which finger
lab={}; vl=np.full(len(V),-1); [vl.__setitem__(list(p.vertices),at[p.index]) for p in me.polygons]
for k in range(1,6):
    c=V[vl==names.index('HandMergedF%dL'%k)]; tip=c[np.argmin(c[:,2])]; lab[min(FN+('thumb',),key=lambda f:np.linalg.norm(J['L%s3'%f][1]-tip))]=names.index('HandMergedF%dL'%k)
print({k:names[v] for k,v in lab.items()}); cut=.030                                                                              # keep his own wrist down to here, new hand from there on
h=.0019; lo=np.array([.17,-.165,.70]); hi=np.array([.365,.03,.95]); ax=[np.arange(lo[i],hi[i],h) for i in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
def cone(p,q,r0,r1,flat=1.):                                         # a rounded limb from p to q; flat < 1 thins it front to back
    d=q-p; L2=d@d; t=np.clip(((P-p)@d)/L2,0,1); o=P-p-t[...,None]*d
    if flat!=1: c=o@n; o=o+n*(c*(1/flat-1))[...,None]
    return np.linalg.norm(o,axis=-1)*(flat if flat!=1 and False else 1)-(r0+(r1-r0)*t)
def smin(x,y,k): e=np.clip(.5+.5*(y-x)/k,0,1); return y+(x-y)*e-k*e*(1-e)
kn=[J['L%s1'%f][0] for f in FN]; q_=V[(V[:,0]>.15)&(np.abs((V-W)@a-cut)<.004)&(np.linalg.norm(V-W,axis=1)<.12)]; wc=q_.mean(0); hl_,hn_=[np.ptp(q_@k)/2 for k in(l,n)]; wc+=l*((q_@l).max()+(q_@l).min()-2*wc@l)/2+n*((q_@n).max()+(q_@n).min()-2*wc@n)/2; print('wrist centre off by mm',((wc-W-a*cut)*1000).round(1),'half sizes mm',hl_*1000,hn_*1000)      # his real wrist, not the bone, decides where the hand starts
pc=(kn[0]+kn[3])/2; wr=wc-a*.02; ov=lambda c,x,y:(lambda o:np.sqrt((((o@l)/x)**2+((o@n)/y)**2))) (P-c)
ta=np.clip((((P-W)@a)-cut)/.030,0,1); cen=wc+(pc*.55+W*.45+a*.03-wc)*0; e_=np.sqrt((((P-wc)@l)/hl_)**2+(((P-wc)@n)/hn_)**2); F=np.maximum((e_-1)*min(hl_,hn_),((P-W)@a)-cut-.012)
for i,(k,b,r) in enumerate(zip(kn,(-.013,-.004,.005,.013),(.0135,.0140,.0132,.0125))): F=smin(F,cone(wc+l*b+a*.010,k-a*.002,.0135,r,.86),.016)       # palm
F=smin(F,cone(wc+l*(hl_-.012)+a*.014+n*.003,kn[3]+l*.002+n*.004-a*.018,.0135,.0115),.014)                                                    # heel under the little finger
th=[J['Lthumb%d'%k] for k in(1,2,3)]; F=smin(F,cone(wc-l*(hl_-.015)+a*.012+n*.004,th[1][0]-(th[1][0]-th[0][0])*.12,.0165,.0112),.016)                       # ball of the thumb
T=smin(cone(th[0][0]*.5+th[0][1]*.5,th[1][0],.0112,.0100),cone(th[1][0],th[1][1],.0098,.0094),.004); T=smin(T,cone(th[2][0],th[2][1]-(th[2][1]-th[2][0])*.12,.0098,.0076,.88),.004); F=smin(F,T,.008); web=cone(th[1][0]*.75+kn[0]*.25-a*.004,kn[0]*.62+th[1][0]*.38-a*.010,.0065,.0075); F=smin(F,web,.014)
rad={'index':(.0098,.0090,.0083,.0070),'middle':(.0102,.0094,.0086,.0072),'ring':(.0097,.0089,.0081,.0068),'little':(.0086,.0078,.0071,.0060)}
G=None
for f in FN:
    b=[J['L%s%d'%(f,k)] for k in(1,2,3)]; r=rad[f]; q=cone(b[0][0],b[0][1],r[0]+.0004,r[1],.97)
    q=smin(q,cone(b[1][0],b[1][1],r[1]+.0005,r[2],.96),.003); q=smin(q,cone(b[2][0],b[2][1]-(b[2][1]-b[2][0])*.10,r[2]+.0004,r[3],.90),.003)
    q=smin(q,cone(b[0][0]+(b[0][1]-b[0][0])*.30+n*.0025,b[0][0]+(b[0][1]-b[0][0])*.72+n*.0022,r[0]*.80,r[0]*.74),.004)                     # soft pads on the palm side
    G=q if G is None else smin(G,q,.0022)
F=smin(F,G,.0065)
v,fc,_,_=measure.marching_cubes(F,0.); v=v*h+lo; keep=((v-W)@a)>cut; fc=fc[keep[fc].all(1)][:,::-1]
# drop crumbs, then a light polish
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E=np.vstack([fc[:,[0,1]],fc[:,[1,2]],fc[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(v),)*2).tocsr(); A=((A+A.T)>0).astype(float); c=cc(A)[1]; big=np.bincount(c[fc[:,0]]).argmax(); fc=fc[c[fc[:,0]]==big]; u,iv=np.unique(fc,return_inverse=True); v=v[u]; fc=iv.reshape(-1,3)
hm=bpy.data.meshes.new('h'); hm.from_pydata(v.tolist(),[],fc.tolist()); hm.update(); ho=bpy.data.objects.new('h',hm); bpy.context.scene.collection.objects.link(ho); bpy.context.view_layer.objects.active=ho
d=ho.modifiers.new('d','DECIMATE'); d.ratio=.42; bpy.ops.object.select_all(action='DESELECT'); ho.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); s_=ho.modifiers.new('s','SMOOTH'); s_.iterations=2; s_.factor=.35; bpy.ops.object.modifier_apply(modifier='s'); print('new hand faces',len(hm.polygons))
nv=np.array([q.co for q in hm.vertices]); nf=[list(p.vertices) for p in hm.polygons]
if np.mean([(np.array(p.center)-(W+a*.07))@np.array(p.normal) for p in hm.polygons])<0: nf=[f[::-1] for f in nf]
gi={g.name:g.index for g in B.vertex_groups}; bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.active; ml=bm.faces.layers.int['muscle']; mi={}
segs=[('L%s%d'%(f,k),J['L%s%d'%(f,k)]) for f in FN+('thumb',) for k in(1,2,3)]
def sd(p,s): d=s[1]-s[0]; t=np.clip((p-s[0])@d/(d@d),0,1); return np.linalg.norm(p-s[0]-np.outer(t,d),axis=1),((p-s[0])@d/(d@d))
# weights: each finger only listens to its own bones, blended at the joints
fi=np.array([np.min([sd(nv,J['L%s%d'%(f,k)])[0]/(1.0 if f!='thumb' else 1.15) for k in(1,2,3)],0) for f in FN+('thumb',)]); own=fi.argmin(0); wt=[{} for _ in nv]; st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1)); face_lab=np.full(len(nv),-1)
for j,f in enumerate(FN+('thumb',)):
    b=[J['L%s%d'%(f,k)] for k in(1,2,3)]; L=[np.linalg.norm(q-p) for p,q in b]; ts=[sd(nv,q)[1]*L[i] for i,q in enumerate(b)]; w1=st((ts[0]+.007)/.016) if f!='thumb' else st((ts[0]+.012)/.034); w2=st((ts[1]+.0055)/.011); w3=st((ts[2]+.0045)/.009); near=st((.030-fi[j])/.012)
    for i in np.where(own==j)[0]:
        x1,x2,x3=w1[i]*near[i],w2[i],w3[i]; h_=1-x1; w=[h_,x1*(1-x2),x1*x2*(1-x3),x1*x2*x3]; wt[i]={'Lhand':w[0],**{'L%s%d'%(f,k+1):w[k+1] for k in range(3)}}
        if ts[0][i]>(.013 if f!='thumb' else .018): face_lab[i]=j
S=np.zeros((len(nv),len(gi))); [S.__setitem__((i,gi[k]),q) for i,w in enumerate(wt) for k,q in w.items()]
e=np.array([q.vertices for q in hm.edges]); dg=np.bincount(e.ravel(),minlength=len(nv))[:,None]
for _ in range(3): T_=np.zeros_like(S); np.add.at(T_,e[:,0],S[e[:,1]]); np.add.at(T_,e[:,1],S[e[:,0]]); S=.5*S+.5*T_/dg
S/=S.sum(1,keepdims=True)
for sd_,sg in(('L',1),('R',-1)):
    M=np.array([sg,1,1]); hl=[i for i,q in enumerate(names) if q.startswith('HandMerged') and q.endswith(sd_)]; W_=W*M; a_=a*M
    kill=[f for f in bm.faces if f[ml] in hl or False]; arm_={gi[q] for q in gi if q[0]==sd_ and (q[1:]in('lo','hand') or q[1:3]=='tw' or any(k in q for k in FN+('thumb',)))}; isarm=lambda f:all(sum(w for k,w in v[dl].items() if k in arm_)>.5 for v in f.verts); far=[f for f in bm.faces if (np.array(f.calc_center_median())-W_)@a_>cut-.004 and np.linalg.norm(np.array(f.calc_center_median())-W_)<.25 and f.calc_center_median().x*sg>.15 and isarm(f)]
    bmesh.ops.delete(bm,geom=list(set(far)),context='FACES'); [bm.verts.remove(q) for q in list(bm.verts) if not q.link_faces]
    ring=[q for q in bm.edges if q.is_boundary and q.verts[0].co.x*sg>.15 and q.verts[0].co.z<1.0]
    nw=[bm.verts.new((p*M).tolist()) for p in nv]; bm.verts.ensure_lookup_table()
    for q,w in zip(nw,S):
        for k in np.where(w>.004)[0]: q[dl][gi[(sd_+B.vertex_groups[int(k)].name[1:]) if B.vertex_groups[int(k)].name[0]=='L' else B.vertex_groups[int(k)].name]]=float(w[k])
    lp=names.index('HandMerged'+sd_); fl=[lab[f] if sd_=='L' else names.index(names[lab[f]][:-1]+'R') for f in FN+('thumb',)]
    for f in nf:
        q=bm.faces.new([nw[i] for i in (f if sg>0 else f[::-1])]); v3=[face_lab[i] for i in f]; k=max(set(v3),key=v3.count); q[ml]=fl[k] if k>=0 and v3.count(k)>=2 else lp; q.smooth=True; q.material_index=0
    ring2=list({ed for q in nw for ed in q.link_edges if ed.is_boundary}); print(sd_,'rings',len(ring),len(ring2))
    wcs,ls,ns=wc*M,l*M,n*M; ang=lambda q:np.arctan2((np.array(q.co)-wcs)@ns,(np.array(q.co)-wcs)@ls)
    def loop(es):                                                       # longest closed loop, in order round the wrist
        nx={}; [nx.setdefault(u,[]).append(w) or nx.setdefault(w,[]).append(u) for u,w in (e.verts for e in es)]; best=[]; seen=set()
        for s0 in nx:
            if s0 in seen: continue
            o=[s0]; seen.add(s0)
            while True:
                m=[q for q in nx[o[-1]] if q not in seen]
                if not m: break
                o.append(m[0]); seen.add(m[0])
            if len(o)>len(best): best=o
        return best
    A_,B_=loop(ring),loop(ring2); print(sd_,'loop',len(A_),len(B_)); out_=[]
    for o in(A_,B_):
        t=np.unwrap([ang(q) for q in o]); o=o if t[-1]>t[0] else o[::-1]; k=int(np.argmin([ang(q) for q in o])); out_.append(o[k:]+o[:k])
    A_,B_=out_; ta,tb=[np.unwrap([ang(q) for q in o]) for o in(A_,B_)]; ta=np.r_[ta,ta[0]+2*np.pi]; tb=np.r_[tb,tb[0]+2*np.pi]; i=j=0
    while i<len(A_) or j<len(B_):
        u=j>=len(B_) or (i<len(A_) and ta[i+1]<=tb[j+1]); p1,p2=A_[i%len(A_)],B_[j%len(B_)]
        if u: t3=(p1,A_[(i+1)%len(A_)],p2); i+=1
        else: t3=(p1,B_[(j+1)%len(B_)],p2); j+=1
        q=bm.faces.new(t3); q[ml]=lp; q.smooth=True; q.material_index=0
    band=[q for q in bm.verts if q.co.x*sg>.15 and abs((np.array(q.co)-W_)@a_-cut)<.010]
    for _ in range(8): bmesh.ops.smooth_vert(bm,verts=band,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
ho_=[e for e in bm.edges if e.is_boundary and abs(e.verts[0].co.x)>.15]; bmesh.ops.holes_fill(bm,edges=ho_,sides=20); bm.faces.ensure_lookup_table(); seen=set()
for f0 in list(bm.faces):                                             # leftover crumbs of the old hand go
    if f0 in seen: continue
    st_=[f0]; seen.add(f0); isl=[f0]
    while st_:
        for e_ in st_.pop().edges:
            for q in e_.link_faces:
                if q not in seen: seen.add(q); st_.append(q); isl.append(q)
    if len(isl)<3000: bmesh.ops.delete(bm,geom=isl,context='FACES')
[bm.verts.remove(q) for q in list(bm.verts) if not q.link_faces]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.normal_update(); bm.to_mesh(me); me.update(); bpy.data.objects.remove(ho); B['hands_done']=1
print('left open at',[tuple(round(c,3) for c in q.verts[0].co) for q in bm.edges if q.is_boundary][:4]); print('open edges',sum(1 for q in bm.edges if q.is_boundary),'faces',len(me.polygons)); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
