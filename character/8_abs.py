# soft athletic abs, side abs and the V at the waist, sculpted into the skin. Run once after 7_sides.py (guarded). Strength: ABS=.68
import bpy,os,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']; K=float(os.environ.get('ABS','.68'))
if B.get('abs_done'): raise SystemExit('already done')
n=len(B.data.vertices); V=np.array([v.co for v in B.data.vertices]); O=V.copy(); st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1))
at=B.data.attributes['muscle']; mid=np.empty(len(at.data),int); at.data.foreach_get('value',mid); names=[str(q).lower() for q in B['muscles']]; tor=np.zeros(n,bool); oth=np.zeros(n,bool)
for p in B.data.polygons: (tor if any(q in names[mid[p.index]] for q in('external oblique','oblique front','serratus','rectus abdominis','xiphoid','costal cart')) else oth)[list(p.vertices)]=True
E=np.array([e.vertices for e in B.data.edges]); deg=np.bincount(E.ravel(),minlength=n)[:,None]
def avg(A): A=A.reshape(n,-1); S=np.zeros_like(A); np.add.at(S,E[:,0],A[E[:,1]]); np.add.at(S,E[:,1],A[E[:,0]]); return S/deg
m=(tor&~oth).astype(float)[:,None]
for _ in range(3): m=np.minimum(tor[:,None],.4*m+.6*avg(m))
m=m[:,0]; x,y,z=np.abs(V[:,0]),V[:,1],V[:,2]; front=1-st((y+.01)/.05)
# 1. wipe the old uneven dips so both halves match
w=(m*front*st((z-.975)/.02)*(1-st((z-1.21)/.03)))[:,None]; S=V.copy()
for _ in range(22): S=.4*S+.6*avg(S)
V+=(S-V)*w*.8
# 2. relief in metres, + is out, - is a groove
G=lambda d,s:np.exp(-(d/s)**2); wd=np.interp(z,[.95,1.00,1.06,1.12,1.18,1.24],[.044,.053,.061,.065,.066,.064]); inn=1-st((x-wd+.006)/.012); r=np.zeros(n)
zs=z-.10*x*(x/.06)                                               # rows bow up a little towards the sides
up=st((z-1.035)/.03); E2=lambda cx,cz,a,b,t:(lambda dx,dz:np.exp(-(((dx*np.cos(t)+dz*np.sin(t))/a)**2+((-dx*np.sin(t)+dz*np.cos(t))/b)**2)**1.5))(x-cx,z-cz)      # soft rounded pad, turned by t
r+=-.0030*G(x,.0085)*st((z-1.0)/.06)                              # middle, fading out below the navel
for q,a,c in((1.176,.0016,.10),(1.118,.0026,.16),(1.064,.0022,.05)): r+=-a*G(z-c*x*(x/.06)*1.0-q,.0095)*np.exp(-(np.maximum(0,x-wd*.70)/.012)**2)
for cz,cx,a,b,h in((1.203,.033,.027,.021,.0024),(1.147,.035,.029,.024,.0040),(1.091,.033,.028,.022,.0036),(1.020,.027,.022,.036,.0020)): r+=h*E2(cx,cz,a,b,.10)      # pads: big on top, one long flat one below the navel
r+=-.0042*G(x-wd-.006,.0120)*st((z-.985)/.04)*(1-.5*st((z-1.17)/.04))      # edge of the abs: a wide soft valley
vl=.975+(x-.050)*.80; r+=-.0026*G((z-vl)*.78,.0105)*st((x-.050)/.025)*(1-st((x-.108)/.025)); r+=.0022*E2(.098,1.045,.022,.034,-.35)     # hint of the V above the waistband, with the side muscle over it
for cx,cz in((.101,1.176),(.098,1.138),(.092,1.102)): r+=.0024*E2(cx,cz,.024,.0140,.62)      # side abs: three soft pads, no slits
front=1-st((y+.055)/.045)
r*=m*K*front**.5*st((z-.955)/.02); N=np.array([v.normal for v in B.data.vertices]); V+=N*r[:,None]
o=np.argsort(-V[:,2]); B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['abs_done']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True); print('relief mm',r.min()*1000,r.max()*1000,'moved',np.abs(V-O).max()*1000)
