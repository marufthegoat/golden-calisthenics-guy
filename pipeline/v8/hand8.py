# grip hand from the CC0 MakeHuman base mesh (MPFB data). Frame: origin wrist, x = thumb side, y = towards fingers, z = back of hand. python3 hand8.py -> hand8.npz
import json,numpy as np
from scipy.optimize import minimize
D='/tmp/dl/mpfb/src/mpfb/data/'; V=[];F=[];g='';J={};GF=[]
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f':
        ix=[int(q.split('/')[0])-1 for q in p[1:]]
        if g=='body': F.append(ix)
        elif g.startswith('joint-l-'): J.setdefault(g[8:],set()).update(ix)
V=np.array(V)*.1; V=np.stack([V[:,0],-V[:,2],V[:,1]],1); jt=lambda n:V[list(J[n])].mean(0)
W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']; FN=['thumb','index','middle','ring','pinky']; B=['lowerarm_l','hand_l']+[f'{f}_0{k}_l' for f in FN for k in(1,2,3)]
w=np.zeros((len(V),len(B)))
for i,b in enumerate(B):
    for a,x in W[b]: w[a,i]=x
Q=np.array([[jt(f'finger-{i+1}-{k+1}') for k in range(4)] for i in range(5)]); wr=jt('hand'); el=jt('elbow')
y=Q[2,0]-wr; y/=np.linalg.norm(y); x=Q[1,0]-Q[4,0]; x-=y*(x@y); x/=np.linalg.norm(x); zz=np.cross(x,y); 
pl=np.mean([Q[i,3]-Q[i,0] for i in(1,2,3)],0); zz=zz if zz@pl<0 else -zz      # relaxed fingers bend towards the palm
R=np.stack([x,y,zz]); loc=lambda p:(p-wr)@R.T; V=loc(V); Q=loc(Q); fa=loc(el); fa/=np.linalg.norm(fa)
keep=(w.sum(1)>.5)&(V[:,1]>-.07); FF=[f for f in F if all(keep[i] for i in f)]; used=np.unique(np.concatenate(FF)); m=-np.ones(len(V),int); m[used]=np.arange(len(used)); V=V[used]; w=w[used]; w/=w.sum(1,keepdims=True); FF=[[m[i] for i in f] for f in FF]
S=1.10; V*=S; Q*=S; print('hand length',Q[2,3,1],'verts',len(V),'forearm dir',fa); print(np.round(Q,3).tolist())
def rot(ax,a): ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
RB=.0165; rad=np.array([.0125,.0098,.0100,.0095,.0085])*S; BY=Q[1:4,0,1].mean()-.004; BZ=Q[1:4,0,2].mean()-RB-.0135; BC=np.array([-.006,BY-.004,BZ]); BU=np.array([1,.20,-.03]); BU/=np.linalg.norm(BU); print('bar',BC)
def chain(i,an):              # an: curl per joint about x (negative = towards the palm), returns joints and transforms
    q_=Q[i,3]-Q[i,0]; A=rot(np.array([0,0,1.]),.9*np.arctan2(q_[0],q_[1])+{1:.02,2:-.02,3:-.05,4:-.10}[i]); T=[]; P=[Q[i,0]]; ax=np.cross(Q[i,3]-Q[i,0],[0,0,1.]) if i else None
    ax=np.array([1.,0,0])*.85+.15*ax/np.linalg.norm(ax)*np.sign(ax[0]); 
    for k in range(3): A=A@rot(ax,-an[k]); T.append((A.copy(),P[-1].copy())); P.append(P[-1]+A@(Q[i,k+1]-Q[i,k]))
    return np.array(P),T
db=lambda p:np.linalg.norm(np.cross(p-BC,BU),axis=-1)
TR={}
for i in(1,2,3,4):
    def cost(a):
        P,_=chain(i,a); s=np.concatenate([P[k]+(P[k+1]-P[k])*np.array([[.5],[1.]]) for k in range(3)]); return ((db(s)-(RB+rad[i]))**2*np.array([.3,1,1,1,1,1])).sum()*1e4+.03*((a-[1.0,1.1,.9])**2).sum()+60*(np.clip(.3-a,0,9)**2).sum()+60*(np.clip(a-1.75,0,9)**2).sum()
    r=min((minimize(cost,x0,method='Nelder-Mead',options=dict(maxiter=4000)) for x0 in([.7,.8,.9],[.8,1.1,.9],[1.,1.,1.])),key=lambda r:r.fun); P,T=chain(i,r.x); TR[i]=T; print(FN[i],np.degrees(r.x).round(),'gap mm',((db(P)-(RB+rad[i]))*1e3).round(1))
def thumb(p):
    A=np.eye(3); T=[]; P=[Q[0,0]]; u=Q[0,1]-Q[0,0]; f=np.cross(Q[0,2]-Q[0,1],[0,0,1.]); f/=np.linalg.norm(f)
    A=rot(np.array([0,1.,0]),p[0])@rot(np.array([1.,0,0]),p[1])@rot(np.array([0,0,1.]),p[2]); T.append((A.copy(),P[0].copy())); P.append(P[0]+A@(Q[0,1]-Q[0,0]))
    for k in(1,2): A=A@rot(np.array([p[5],p[6],1.]),p[2+k]); T.append((A.copy(),P[-1].copy())); P.append(P[-1]+A@(Q[0,k+1]-Q[0,k]))
    return np.array(P),T
ix=chain(1,[1.2,1.4,.8])[0]
bx=BC+BU*(Q[1,0,0]-BC[0]); tip=bx+np.array([.012,.008,-(RB+rad[0]+.006)]); mid=bx+np.array([.026,-.018,-(RB+rad[0])*.6])
def ct(p):
    P,_=thumb(p); return (((P[3]-tip)**2).sum()+.7*((P[2]-mid)**2).sum())*1e4+.03*(p[:3]**2).sum()+.05*(np.clip(np.abs(p[3:5])-1.1,0,9)**2).sum()+.02*(p[5:]**2).sum()+.004*(p[3:5]**2).sum()
r=min((minimize(ct,x0,method='Nelder-Mead',options=dict(maxiter=20000,maxfev=20000,xatol=1e-5,fatol=1e-7)) for x0 in([0,-.5,0,.4,.4,0,0],[.5,-.5,.3,-.4,-.4,0,0],[-.5,-.8,0,.5,.5,.5,0])),key=lambda r:r.fun); P,T=thumb(r.x); TR[0]=T; print('thumb',r.x.round(2),r.fun,'tip err mm',(np.linalg.norm(P[3]-tip)*1e3).round(1),(np.linalg.norm(P[2]-mid)*1e3).round(1))
O=V*(w[:,0]+w[:,1])[:,None]
for i in range(5):
    for k in range(3):
        A,p=TR[i][k]; O+=w[:,[2+3*i+k]]*((V-Q[i,k])@A.T+p)
lab=np.argmax(np.stack([w[:,0],w[:,1]]+[w[:,2+3*i:5+3*i].sum(1) for i in range(5)],1),1)
tri=[t for f in FF for t in([f[0],f[1],f[2]],[f[0],f[2],f[3]])]; np.savez('hand8.npz',V=O,F=np.array(tri),lab=lab,BC=BC,BU=BU,RB=RB,Q=Q,fa=fa,rest=V)
