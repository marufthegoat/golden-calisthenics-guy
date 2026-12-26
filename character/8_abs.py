# soft athletic abs, side abs and the V at the waist, sculpted into the skin. Run once after 7_sides.py (guarded). Strength: ABS=1.45
import bpy,os,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']; K=float(os.environ.get('ABS','1.45'))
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
# 1b. round the trunk: flat like a wall before, now the sides wrap back from the edge of the abs
V[:,1]+=.020*np.clip((np.abs(V[:,0])-.045)/.085,0,1)**1.35*st((z-.965)/.03)*(1-st((z-1.17)/.06))*np.sqrt(m)*front
# 2. relief in metres, + is out, - is a groove
G=lambda d,s:np.exp(-(d/s)**2); wd=np.interp(z,[.95,1.00,1.06,1.12,1.18,1.24],[.044,.053,.061,.065,.066,.064]); inn=1-st((x-wd+.006)/.012); r=np.zeros(n)
zs=z-.10*x*(x/.06)                                               # rows bow up a little towards the sides
up=st((z-1.035)/.03); E2=lambda cx,cz,a,b,t:(lambda dx,dz:np.exp(-(((dx*np.cos(t)+dz*np.sin(t))/a)**2+((-dx*np.sin(t)+dz*np.cos(t))/b)**2)**1.5))(x-cx,z-cz)      # soft rounded pad, turned by t
sd=np.tanh(V[:,0]/.010); zz=z-.0035*sd                           # real abs never line up: one side sits a little higher than the other
P=lambda cx,cz,a,b,t:(lambda dx,dz:np.exp(-((dx*np.cos(t)+dz*np.sin(t))/a)**2-((-dx*np.sin(t)+dz*np.cos(t))/b)**2))(x-cx,zz-cz)      # soft mound, no edge
r+=-.0024*G(x,.0110)*st((z-1.02)/.08)                              # middle, gone below the navel
for q,a_,c,cx,w_ in((1.180,.0010,.22,.022,.024),(1.121,.0024,.20,.026,.030),(1.067,.0015,.05,.022,.026)): r+=-a_*G(zz-c*x*(x/.06)-q,.0120)*np.exp(-((x-cx)/w_)**2)      # rows: uneven spacing, slanted, strongest in the middle one, fading out sideways
for cx,cz,a_,b_,h in((.032,1.208,.030,.022,.0018),(.034,1.150,.030,.025,.0032),(.031,1.094,.028,.024,.0026),(.026,1.018,.025,.040,.0014)): r+=h*P(cx,cz,a_,b_,.12)
r+=-.0040*G(x-wd-.008,.0170)*st((z-.99)/.06)*(1-.6*st((z-1.16)/.06))      # edge of the abs: one wide soft valley
vl=.980+(x-.050)*.85; r+=-.0026*G((z-vl)*.76,.0150)*st((x-.050)/.03)*(1-st((x-.110)/.03)); r+=.0030*P(.100,1.045,.028,.045,-.30)      # V and the side muscle over it, both gentle
for cx,cz,h,t in((.108,1.178,.0020,.60),(.101,1.132,.0026,.80)): r+=h*P(cx,cz,.028,.0190,t)      # side abs: two broad soft swells, different sizes
front=1-st((y+.035)/.05)
r*=m*K*front**.5*st((z-.955)/.02); N=np.array([v.normal for v in B.data.vertices]); V+=N*r[:,None]
o=np.argsort(-V[:,2]); B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['abs_done']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True); print('relief mm',r.min()*1000,r.max()*1000,'moved',np.abs(V-O).max()*1000)
