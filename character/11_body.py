# back muscles, a clean breastbone and calmer legs. Run once after 10_hair.py (guarded)
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); B=bpy.data.objects['Body']
if B.get('body_done'): raise SystemExit('already done')
n=len(B.data.vertices); V=np.array([v.co for v in B.data.vertices]); O=V.copy(); st=lambda x:(lambda k:k*k*(3-2*k))(np.clip(x,0,1)); names=[str(q).lower() for q in B['muscles']]; mid=np.empty(len(B.data.polygons),int); B.data.attributes['muscle'].data.foreach_get('value',mid)
def zone(keys,no=()):
    m=np.zeros(n,bool); o=np.zeros(n,bool)
    for p in B.data.polygons: (m if any(k in names[mid[p.index]] for k in keys) and not any(k in names[mid[p.index]] for k in no) else o)[list(p.vertices)]=True
    return m&~o
E=np.array([e.vertices for e in B.data.edges]); dg=np.bincount(E.ravel(),minlength=n)[:,None]
def avg(A): S=np.zeros_like(A); np.add.at(S,E[:,0],A[E[:,1]]); np.add.at(S,E[:,1],A[E[:,0]]); return S/dg
def soft(m,k=6): m=m.astype(float)[:,None]; b=m>0; [m:=np.where(b,.4*m+.6*avg(m),0) for _ in range(k)]; return m[:,0]
def iron(w,k,a):
    global V; S=V.copy()
    for _ in range(k): S=.4*S+.6*avg(S)
    V+=(S-V)*(np.clip(w,0,1)*a)[:,None]
x,y,z=np.abs(V[:,0]),V[:,1],V[:,2]; G=lambda d,s:np.exp(-(d/s)**2)
def seg(p,q,s,u=x,w=z): p,q=np.array(p),np.array(q); d=q-p; t=np.clip(((u-p[0])*d[0]+(w-p[1])*d[1])/(d@d),0,1); return G(np.hypot(u-p[0]-t*d[0],w-p[1]-t*d[1]),s)*(.35+.65*np.sin(np.pi*np.clip(t,.06,.94)))
P=lambda cx,cz,a,b,t:(lambda dx,dz:np.exp(-((dx*np.cos(t)+dz*np.sin(t))/a)**2-((-dx*np.sin(t)+dz*np.cos(t))/b)**2))(x-cx,z-cz)
# chest: no dots along the breastbone, only one soft groove
front=1-st((y+.03)/.04); iron(front*st((.040-x)/.018)*st((z-1.225)/.02)*(1-st((z-1.44)/.03)),40,.92); iron(front*st((.12-x)/.03)*st((z-1.40)/.02)*(1-st((z-1.475)/.02)),45,.85)
# back: wipe the uneven dips, then lay in the big muscles
bk=soft(zone(('trapezius','latissimus','infraspinatus','teres','scapula','external oblique','gluteus medius','spinal part')),8)*st((y-.005)/.035); iron(bk*st((z-.985)/.03)*(1-st((z-1.45)/.04)),26,.85)
r=np.zeros(n); sd=np.tanh(V[:,0]/.012); zz=z-.002*sd
r+=-.0046*G(x,.0135)*st((z-.99)/.05)*(1-st((z-1.31)/.10))                                                                   # spine
r+=.0034*G(x-.030,.0170)*st((z-.985)/.05)*(1-st((z-1.17)/.08))                                                             # the two long columns beside it
r+=.0050*P(.092,1.372,.040,.030,-.55)+.0040*P(.118,1.318,.036,.021,-.45)                                                    # shoulder blade, and the muscle under it
r+=-.0034*seg((.054,1.415),(.068,1.315),.0170)-.0042*seg((.070,1.312),(.135,1.352),.0110)-.0030*seg((.100,1.290),(.150,1.318),.0100)     # inner edge of the blade, its lower edge, the fold by the armpit
r+=-.0040*seg((.060,1.300),(.008,1.160),.0125)+.0030*P(.030,1.285,.024,.060,.38)                                            # lower trap: a long V
r+=.0044*P(.105,1.235,.036,.062,.32)-.0040*seg((.118,1.120),(.040,1.020),.0140)                                             # lats, and where they run into the lower back
r+=.0032*P(.040,1.405,.030,.026,.2)
r*=1.55*bk*st((z-.98)/.03)*(1-st((z-1.45)/.03)); N=np.array([v.normal for v in B.data.vertices]); V+=N*r[:,None]; iron(bk,5,.5)
# legs: take out the small ripples that turn into streaks
iron(soft(zone(('femoris','vastus','adductor','gracilis','sartorius','semi','gastrocnemius','soleus','tibialis anterior','fibul','left tibia','right tibia','pectineus'),('foot','tendon')),8),9,.7)
B.data.vertices.foreach_set('co',V.ravel()); B.data.update(); B['body_done']=1; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True); print('moved up to mm',np.abs(V-O).max()*1000)
