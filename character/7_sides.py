# clean sides: one smooth taper from the armpit to the waist, no rib lumps beside the arms. Run once after 6_belly.py (guarded)
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']
if B.get('sides_fixed'): raise SystemExit('already done')
n=len(B.data.vertices); V=np.array([v.co for v in B.data.vertices]); O=V.copy(); st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1))
at=B.data.attributes['muscle']; mid=np.empty(len(at.data),int); at.data.foreach_get('value',mid); names=[str(q).lower() for q in B['muscles']]
tor=np.zeros(n,bool); pec=np.zeros(n,bool)
for p in B.data.polygons:
    k=names[mid[p.index]]
    if any(q in k for q in('external oblique','oblique front','serratus','latissimus','rectus abdominis','gluteus medius')): tor[list(p.vertices)]=True
    if 'pectoralis' in k: pec[list(p.vertices)]=True
tor&=~pec&(V[:,2]>.93)&(V[:,2]<1.30)
E=np.array([e.vertices for e in B.data.edges]); deg=np.bincount(E.ravel(),minlength=n)[:,None]
def avg(A): A=A.reshape(n,-1); S=np.zeros_like(A); np.add.at(S,E[:,0],A[E[:,1]]); np.add.at(S,E[:,1],A[E[:,0]]); return S/deg
z=V[:,2]; sg=np.sign(V[:,0]); x0=.06; zs=np.arange(.94,1.29,.005); band=st((z-.965)/.03)*(1-st((z-1.25)/.045))*(1-st((V[:,1]-.015)/.055))                    # the back keeps its own V
kn=np.hanning(9); kn/=kn.sum(); tg=np.convolve(np.pad(np.interp(zs,[.94,.97,1.00,1.03,1.07,1.11,1.15,1.19,1.23,1.27,1.29],[.134,.1275,.1240,.1262,.1325,.1425,.1530,.1622,.1692,.1735,.1760]),4,mode='edge'),kn,'valid')
def width(A):
    h=np.array([np.abs(A[q,0]).max() if (q:=tor&(np.abs(z-a)<.008)).any() else np.nan for a in zs]); ok=~np.isnan(h); h=np.interp(zs,zs[ok],h[ok]); k=np.hanning(19); k/=k.sum(); return np.convolve(np.pad(h,9,mode='edge'),k,'valid')      # wide average: a height-by-height fit leaves stripes
def push(A):                                                    # squeeze every height to the wanted width; the skin that joins the arm follows and fades out into it
    ax=np.abs(A[:,0]); h=np.interp(z,zs,width(A)); d=(np.interp(z,zs,tg)-h)*np.clip((ax-x0)/(h-x0),0,1.05)*band*tor; e=d[:,None].copy()
    for _ in range(26): e=np.where(tor[:,None],d[:,None],.97*avg(e))
    e=np.where(tor[:,None],e,.0+e); A[:,0]+=sg*e[:,0]
w=(st((np.abs(O[:,0])-.07)/.04)*band)[:,None]*tor[:,None]
for _ in range(8): w=np.maximum(w*tor[:,None],.8*avg(w))
def iron(A,k,a):
    S=A.copy()
    for _ in range(k): S=.4*S+.6*avg(S)
    A+=(S-A)*np.clip(w,0,1)*a
push(V); iron(V,60,.9); push(V); iron(V,30,.9)
B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['sides_fixed']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
r=lambda A:[round(float(q*100),1) for q in width(A)[4::4]]; print('half width before',r(O)); print('half width after ',r(V)); print('max move cm',np.abs(V-O).max()*100,'mirror gap',abs(V[:,0].max()+V[:,0].min()))
