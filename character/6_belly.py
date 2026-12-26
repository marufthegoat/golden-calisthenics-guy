# natural stomach: ribs tucked under the chest, lower belly filled out. Run once on a freshly built golden_guy.blend (guarded)
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']
if B.get('belly_fixed'): raise SystemExit('already done')
n=len(B.data.vertices); V=np.empty(n*3); B.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); z=V[:,2]; st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1))
dy=np.interp(z,[.88,.93,.97,1.00,1.04,1.08,1.12,1.16,1.20,1.22,1.25],[0,-.006,-.008,-.009,-.009,-.003,.005,.011,.012,.008,0]); dy=np.where((z<.88)|(z>1.25),0,dy)
k=1-st((np.abs(V[:,0])-.075)/.075); f=st((-.015-V[:,1])/.05); arm=np.abs(V[:,0])<.16; V[:,1]+=dy*k*f*arm
import collections; nb=[[] for _ in range(n)]
for e in B.data.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
w=st((z-.96)/.03)*(1-st((z-1.20)/.04))*k*f*arm; S_=V.copy()                                     # take the ripples out of the profile, keep the abs
for _ in range(5): S_[:,1]=.5*S_[:,1]+.5*np.array([S_[q,1].mean() for q in nb])
V[:,1]+=(S_[:,1]-V[:,1])*w*.65; ai=[g.index for g in B.vertex_groups if g.name[0] in 'LR' and g.name[1:] not in('clav','th','sn','ft')]; aw=np.array([sum(g.weight for g in v.groups if g.group in ai) for v in B.data.vertices])
r=st((z-1.04)/.05)*(1-st((z-1.20)/.05))*st((np.abs(V[:,0])-.085)/.03)*(1-st((aw-.05)/.25))*st((.06-V[:,1])/.04); R_=V.copy()                                   # ribs beside the arm: fill the little pits that show as dark dots
for _ in range(14): R_=.4*R_+.6*np.array([R_[q].mean(0) for q in nb])
V+=(R_-V)*(r*.85)[:,None]; B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['belly_fixed']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
q=np.abs(np.abs(V[:,0])-.04)<.008; print([(round(float(a),2),round(float(V[q&(np.abs(z-a)<.008)][:,1].min()),3)) for a in np.arange(.96,1.3,.04)])
