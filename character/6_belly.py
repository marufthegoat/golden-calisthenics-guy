# natural stomach: ribs tucked under the chest, lower belly filled out. Run once on a freshly built golden_guy.blend (guarded)
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']
if B.get('belly_fixed'): raise SystemExit('already done')
n=len(B.data.vertices); V=np.empty(n*3); B.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); z=V[:,2]; st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1))
dy=np.interp(z,[.88,.93,.97,1.00,1.04,1.08,1.12,1.16,1.20,1.225,1.255],[0,-.006,-.008,-.009,-.008,.004,.017,.026,.028,.019,0]); dy=np.where((z<.88)|(z>1.25),0,dy)
ai=[g.index for g in B.vertex_groups if g.name[0] in 'LR' and g.name[1:] not in('clav','th','sn','ft')]; aw=np.array([sum(g.weight for g in v.groups if g.group in ai) for v in B.data.vertices]); k=(1-st((np.abs(V[:,0])-.095)/.065))*(1-st((aw-.05)/.3)); f=st((-.015-V[:,1])/.05); arm=np.abs(V[:,0])<.16; V[:,1]+=dy*k*f*arm
import collections; nb=[[] for _ in range(n)]
for e in B.data.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
w=st((z-.96)/.03)*(1-st((z-1.20)/.04))*k*f*arm; S_=V.copy()                                     # take the ripples out of the profile, keep the abs
for _ in range(5): S_[:,1]=.5*S_[:,1]+.5*np.array([S_[q,1].mean() for q in nb])
V[:,1]+=(S_[:,1]-V[:,1])*w*.65; ai=[g.index for g in B.vertex_groups if g.name[0] in 'LR' and g.name[1:] not in('clav','th','sn','ft')]; aw=np.array([sum(g.weight for g in v.groups if g.group in ai) for v in B.data.vertices])
at=B.data.attributes['muscle']; mid=np.empty(len(at.data),int); at.data.foreach_get('value',mid); names=list(B['muscles']); pec=np.zeros(n,bool); tor=np.zeros(n,bool)
for p in B.data.polygons:
    if 'ectoralis major' in str(names[mid[p.index] if at.domain=='FACE' else 0]): pec[list(p.vertices)]=True
    if any(q in str(names[mid[p.index]]).lower() for q in('oblique','rectus abdominis','serratus')): tor[list(p.vertices)]=True
tor&=~pec; import collections; nb=[[] for _ in range(n)]
for e in B.data.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
tm=tor.astype(float)
for _ in range(4): tm=np.minimum(tor,.4*tm+.6*np.array([tm[q].mean() for q in nb]))
r=st((z-1.04)/.05)*(1-st((z-1.20)/.05))*st((np.abs(V[:,0])-.06)/.03)*tm*st((.06-V[:,1])/.04); R_=V.copy()                                   # ribs beside the arm: fill the little pits that show as dark dots
for _ in range(22): R_=.4*R_+.6*np.array([R_[q].mean(0) for q in nb])
V+=(R_-V)*(r*.85)[:,None]; 
# the ribs either side must not stick out past the middle: pull anything in front of this wall back to it (chest muscle itself stays put)
x=np.abs(V[:,0]); wall=np.interp(x,[0,.03,.06,.09,.12,.15],[-.111,-.114,-.112,-.105,-.092,-.066]); kx=st((x-.045)/.05); wall=wall-(1-kx)*np.interp(z,[1.10,1.14,1.18,1.21,1.24],[0,.002,.009,.017,.028])-kx*np.interp(z,[1.06,1.10,1.14,1.18,1.21,1.24],[0,.005,.013,.023,.032,.043]); over=np.maximum(wall-V[:,1],0)*st((z-1.05)/.05)*(1-st((z-1.205)/.045))*tor*(V[:,1]<-.03)
o=over
for _ in range(10): o=.4*o+.6*np.array([o[q].mean() for q in nb])
V[:,1]+=o*tm**.5; w=tm*st((z-1.06)/.04)*(V[:,1]<0); S_=V[:,1].copy()
for _ in range(8): S_=.4*S_+.6*np.array([S_[q].mean() for q in nb])
V[:,1]+=(S_-V[:,1])*w*.8
B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['belly_fixed']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
q=np.abs(np.abs(V[:,0])-.04)<.008; print([(round(float(a),2),round(float(V[q&(np.abs(z-a)<.008)][:,1].min()),3)) for a in np.arange(.96,1.3,.04)])
