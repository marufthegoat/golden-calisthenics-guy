# loose pieces -> one closed skin: fill each limb as a volume, join, take the smooth outer surface
import numpy as np,pickle,time
from scipy import ndimage as nd
from skimage.measure import marching_cubes
P,_=pickle.load(open('parts.pkl','rb')); vx=.002; rng=np.random.RandomState(0)
skip=lambda n:n.startswith(('Hair','Eye','Shorts','Waistband')); B=[p for p in P if not skip(p[0])]
lo=np.min([p[1].min(0) for p in B],0)-.03; hi=np.max([p[1].max(0) for p in B],0)+.03; mx=max(-lo[0],hi[0]); mx=np.ceil(mx/vx)*vx; lo[0],hi[0]=-mx,mx; N=np.round((hi-lo)/vx).astype(int); print(N,N.prod()/1e6)
def cls(n,V):
    c=V.mean(0); s='L' if c[0]>0 else 'R'
    if n.startswith('HandMerged'): return 'hand'+n[-1]
    if n in('HeadMerged','NeckFill'): return 'torso'
    if abs(c[0])>.155 and .68<c[2]<1.46: return 'arm'+s
    return 'leg'+s if c[2]<.80 else 'torso'
off=lambda a:np.where(np.abs(a-.5)<.03,np.where(a>=.5,.53,.47),a).astype(np.float32)      # keeps every triangle a real size
occ={}
for n,V,F in B:
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; k=np.maximum(1,np.ceil(ar/(.0011**2))).astype(int); i=np.repeat(np.arange(len(F)),k); r=rng.rand(len(i),2); s=np.sqrt(r[:,:1]); q=a[i]*(1-s)+b[i]*s*(1-r[:,1:])+c[i]*s*r[:,1:]
    g=np.floor((q-lo)/vx).astype(int); o=occ.setdefault(cls(n,V),np.zeros(N,bool)); o[g[:,0],g[:,1],g[:,2]]=True
SH=np.zeros(N,bool)
for n,V,F in P:
    if not n.startswith('Shorts'): continue
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; k=60; i=np.repeat(np.arange(len(F)),k); r=rng.rand(len(i),2); q_=np.sqrt(r[:,:1]); q=a[i]*(1-q_)+b[i]*q_*(1-r[:,1:])+c[i]*q_*r[:,1:]; g=np.floor((q-lo)/vx).astype(int); SH[g[:,0],g[:,1],g[:,2]]=True
for j in range(N[2]): SH[:,:,j]=nd.binary_fill_holes(nd.binary_closing(SH[:,:,j],iterations=2)) if SH[:,:,j].any() else False
def close(m,r):
    ix=np.where(m); a=[max(x.min()-r-3,0) for x in ix]; b=[x.max()+r+4 for x in ix]; sl=tuple(slice(p,q) for p,q in zip(a,b)); s=np.pad(m[sl],r+2)
    d=nd.distance_transform_edt(~s)<=r; d=nd.distance_transform_edt(d)>r; d|=s
    for ax in range(3):                                      # fill what is sealed in every slice too
        for j in range(d.shape[ax]): t=[slice(None)]*3; t[ax]=j; d[tuple(t)]=nd.binary_fill_holes(d[tuple(t)])
    o=np.zeros_like(m); k=r+2; o[sl]=d[k:-k,k:-k,k:-k]; return o
full={k:close(m,1 if k[:4]=='hand' else 5) for k,m in occ.items()}; print({k:int(v.sum()) for k,v in full.items()})
z=lo[2]+vx*(np.arange(N[2])+.5); x=lo[0]+vx*(np.arange(N[0])+.5)
T=full['torso']; A=full['armL']|full['armR']|full['handL']|full['handR']; near=nd.binary_dilation(A,iterations=2); low=z<1.27; T[:,:,low]&=~near[:,:,low]
S=T|A|full['legL']|full['legR']; S[np.ix_(np.abs(x)<.0035,np.ones(N[1],bool),z<.80)]=False
e=nd.binary_erosion(SH,iterations=3); zs=np.where(SH.any((0,1)))[0]; e[:,:,:zs[0]+14]=False; e[:,:,zs[-1]-12:]=False; S|=e          # solid hips under the shorts
for z0,z1,g_ in((.70,.78,.007),(-1,.70,.012)): S[np.ix_(np.abs(x)<g_,np.ones(N[1],bool),(z>=z0)&(z<z1))]=False      # a real gap between the legs
S|=S[::-1]; hand_=full['handL']|full['handR']; full['handL']|=full['handR'][::-1]; full['handR']|=full['handL'][::-1]                       # same left and right
l,n=nd.label(S); sz=np.bincount(l.ravel()); sz[0]=0; S=l==sz.argmax(); print('islands',n,'kept',sz.max()/sz.sum())
hand=(full['handL']|full['handR'])
f=nd.gaussian_filter(S.astype(np.float32),1.7); fh=nd.gaussian_filter(S.astype(np.float32),.9); fl=nd.gaussian_filter(S[:,:,:int((.72-lo[2])/vx)].astype(np.float32),2.5); zz=z[:fl.shape[2]]; wl=np.clip((.70-zz)/.05,0,1)*np.clip((zz-.10)/.05,0,1); f[:,:,:fl.shape[2]]=f[:,:,:fl.shape[2]]*(1-wl)+fl*wl      # calmer legs
w=nd.gaussian_filter(nd.binary_dilation(hand,iterations=2).astype(np.float32),2); f=f*(1-w)+fh*w
V,F,_,_=marching_cubes(f,.5); V=V*vx+lo+vx/2; np.savez('skin_raw.npz',V=V.astype(np.float32),F=F[:,::-1]); print(V.shape,F.shape,V.min(0),V.max(0))

V,F,_,_=marching_cubes(off(f[::2,::2,::2]),.5,allow_degenerate=False); np.savez('skin_lo.npz',V=(V*2*vx+lo+vx/2).astype(np.float32),F=F[:,::-1]); print(F.shape)
SH|=SH[::-1]; g=nd.gaussian_filter(SH.astype(np.float32),2.2); V,F,_,_=marching_cubes(off(np.pad(g,2)[::2,::2,::2]),.5,allow_degenerate=False); np.savez('shorts_raw.npz',V=(V*2*vx+lo+vx/2-2*vx).astype(np.float32),F=F[:,::-1])
