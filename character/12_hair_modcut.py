# his messy mod cut as real 3D strands, taken from the approved front and 3/4 drawings (../hair_locks.py). python3 12_hair_modcut.py
import bpy,re,numpy as np,cv2
from mathutils import Vector; from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='golden_guy_hair1.blend'); H=bpy.data.objects['Hair']; B=bpy.data.objects['Body']; S=3400/bpy.context.scene.camera.data.ortho_scale; print('px per m',S)
src=open('../hair_locks.py').read(); cut=src.index("'34':dict(")
def tips(t,k): return [(float(a),(float(b) if float(b)>64 else 64-(64-float(b))*.76)) for a,b in re.findall(r'T([\d.]+),([\d.]+)',re.search(r"\b%s='([^']*)'"%k,t).group(1))]
C=np.array([0,-.004,1.632]); CAP=np.array([.100,.126,.1220]); PO=np.array([.030,.030,.130]); PO/=np.linalg.norm(PO); U=lambda px:(px-850)/S; Z=lambda py:.8696+(1700-py)/S; rng=np.random.default_rng(4)
pt=lambda th,r,z:np.array([r*np.sin(np.radians(th)),C[1]-r*np.cos(np.radians(th)),z])
bv=[v.co for v in B.data.vertices]; body=BVHTree.FromPolygons(bv,[list(p.vertices) for p in B.data.polygons if bv[p.vertices[0]].z>1.48])
T=[]                                                                              # (tip, width, sideways swing, how late it leaves the head, layer height)
def add(p,w,sw=0.,fl=.42,lay=.003,th=.24): T.append((np.array(p),w,sw,fl,lay,th))
size=lambda big:.050 if big else .030
for t,sec in((src[:cut],'f'),(src[cut:],'q')):
    for k in 'RL':
        q=tips(t,k)
        for i,(x,y) in enumerate(q):
            sg=1 if k=='R' else -1; u=U(x); r=abs(u) if sec=='f' else (u-.0095 if sg>0 else .0095-u); th=(90 if sec=='f' else 125)*sg if (sec=='f' or sg>0) else -55
            nb=min([np.hypot(x-a,y-b) for a,b in q if (a,b)!=(x,y)]); add(pt(th+(3 if i%2 else -3),max(r,.012),Z(y)-(.013 if k=='R' and 60<y<112 else .005 if k=='R' and y<=60 else 0)),np.clip(nb/S*1.25,.024,.056),.05*sg,.46 if y>150 else .55,.003 if y>150 else .006,(.46 if i%3 else .34) if y>150 else .30)
fr=[{(817.,404.):(846.,402.),(857.,366.):(819.,360.)}.get(q,q) for q in tips(src[:cut],'F')]      # the long middle bang sits dead centre, so neither eye is covered from the 3/4 view
for i,(x,y) in enumerate(fr):
    X=U(x); add((X,C[1]-.131*np.sqrt(max(1-(X/.104)**2,.05)),Z(y)),[.034,.040,.036,.046,.028,.046,.036,.030,.042][i%9],-.10 if X<.03 else .06,.18,.006,.34)
for x,y in tips(src[cut:],'F')[:4]: s_=np.clip((U(x)-.0095)/.112,-1,1); th=np.degrees(np.arcsin(s_))+35; add(pt(th,.112,Z(y)),.038,.05,.24,.004)
add(pt(-62,.103,Z(442)),.030,-.04,.2,.003)
for X,z,w in((-.074,1.612,.040),(-.052,1.622,.042),(-.030,1.628,.044),(-.008,1.624,.042),(.014,1.630,.044),(.034,1.624,.040),(.050,1.632,.036),(.066,1.616,.040),(.082,1.606,.036)): add((X,C[1]-.129*np.sqrt(max(1-(X/.106)**2,.05)),z),w,rng.uniform(-.14,.10),.15,.002)       # short ones behind the bangs
# the rest of the head, uneven on purpose: heavy clumps beside thin strands
def ring(z,ths,out,ws,fl,lay,jt=8,lo=.62,th_=.26):
    for i,th in enumerate(ths): th=th+rng.uniform(-jt,jt); zz=z+rng.uniform(-.014,.014); big=rng.random()<.45; cz=np.sqrt(max(1-((zz-C[2])/CAP[2])**2,.12)); r=1/np.hypot(np.sin(np.radians(th))/CAP[0],np.cos(np.radians(th))/CAP[1])*max(cz,.80 if zz<C[2] else 0); add(pt(th,r+out*rng.uniform(.6,1.25),zz),ws*(1.25 if big else lo),rng.uniform(-.16,.16),fl,lay*rng.uniform(.6,1.3),th_)
ring(1.737,range(-170,185,36),.016,.034,.5,.006); ring(1.703,range(-150,190,32),.020,.040,.45,.005); ring(1.664,[-120,-142,-164,172,152,140,108,72,-72,-104],.022,.042,.45,.005); ring(1.622,[-112,-134,-156,-178,162,144,106,74,-74],.026,.042,.45,.004); ring(1.570,range(100,262,16),.012,.044,.32,.004,4,.85,.4); ring(1.585,[-108,-126,-146,-166,176,156,140,108],.020,.038,.40,.003); ring(1.548,range(106,258,14),.006,.044,.28,.003,3,.8,.42); ring(1.526,[121,140,166,186,212,236],.008,.040,.28,.002,5,.8,.5)
for th,z,out,w in((178,1.712,.020,.040),(193,1.686,.026,.046),(171,1.668,.020,.028),(184,1.640,.030,.050),(196,1.612,.020,.030),(176,1.596,.026,.044),(150,1.742,.018,.036),(200,1.738,.018,.030),(4,1.738,.022,.036),(-9,1.712,.042,.046),(5,1.700,.030,.030),(-4,1.668,.030,.036),(8,1.684,.022,.030),(-3,1.664,.014,.040)):      # so the side view has a messy edge too
    cz=np.sqrt(max(1-((z-C[2])/CAP[2])**2,.12)); add(pt(th,CAP[1]*max(cz,.86 if z<C[2] else 0)+out,z),w,rng.uniform(-.08,.08),.44,.003,.44)
# noise that belongs to the head, so the shine stays put when he moves: long along the hair, thin across it
def tex(seed,sa,sp): n=rng_(seed).standard_normal((256,900)).astype(np.float32); n=np.tile(n,(1,3)); n=cv2.GaussianBlur(n,(0,0),sigmaX=sa,sigmaY=sp)[:,900:1800]; return n/n.std()
rng_=np.random.default_rng; NA,NB=tex(7,5.5,15),tex(5,32,26); ex=np.cross(PO,[0,1,0]); ex/=np.linalg.norm(ex); ey=np.cross(PO,ex)
def look(t,p): d=p-C; d/=np.linalg.norm(d); ph=np.arccos(np.clip(d@PO,-1,1)); az=(np.arctan2(d@ey,d@ex)/(2*np.pi))%1; return cv2.remap(t,np.float32([[az*899]]),np.float32([[min(ph/2.6,1)*255]]),1)[0,0],ph
V=[];F=[];K=[]                                                                    # K: per point (streak noise, broad light, parting/rim)
def capr(d): return 1/np.sqrt(((d/CAP)**2).sum())
NT,NU=30,9
def lock(tip,w,sw,fl,lay,th,j):
    q=tip-C; Rq=np.linalg.norm(q); td=q/Rq; om=np.arccos(np.clip(td@PO,-1,1)); side=np.cross(PO,td); side/=np.linalg.norm(side)+1e-9; t0=1-min(max(.80/om,.72),3.) ; b=len(V); P=[]
    for i in range(NT+1):
        t=t0+(1-t0)*i/NT; x=(t-t0)/(1-t0); a=(1-t)*om; d=(np.sin(a)*PO+np.sin(om-a)*td)/np.sin(om)+side*sw*np.sin(np.pi*x)*.6; d/=np.linalg.norm(d); f=np.clip((x-(1-fl))/fl,0,1)**1.55; P.append(C+d*((capr(d)+lay*min(1,x*4)-.004*(x<.05))*(1-f)+Rq*f))
    P=np.array(P); off=rng.uniform(-.25,.25); rim=(j%3==0); edge=rng.uniform(.3,1.)
    for i in range(NT+1):
        x=i/NT; Tn=P[min(i+1,NT)]-P[max(i-1,0)]; Tn/=np.linalg.norm(Tn); o=P[i]-C; o-=Tn*(o@Tn); o/=np.linalg.norm(o); s=np.cross(Tn,o); q_=w*np.interp(x,[0,.15,.5,.76,.9,1],[.55,.85,1,.70,.36,0])
        for u in np.linspace(-1,1,NU):
            p=P[i]+s*u*q_/2+o*((1-u*u)*th*q_-(.03+.42*(th-.24))*q_); V.append(p); n,ph=look(NA,p); m,_=look(NB,p); band=1.30*np.exp(-((ph-.92)/.42)**2)+.50*np.exp(-((ph-1.55)/.30)**2); d_=(p-C)/np.linalg.norm(p-C); K.append((n*1.0+off*1.6,band*np.clip(1.5+.65*m,.45,2.6)+.95*np.exp(-(1-d_@np.array([.18,-.86,.48]))/.055),(-max(abs(u)-.72,0)/.28*edge*min(1,x*3)) if not(rim and u>.4) else (2.3*np.exp(-((u-.82)/.10)**2)*np.clip((x-.3)*5,0,1)*np.clip((.97-x)*8,0,1))))
    for i in range(NT):
        for k in range(NU-1): a=b+i*NU+k; F.append([a,a+1,a+1+NU,a+NU])
        a=b+i*NU; F.append([a+NU-1,a,a+NU,a+2*NU-1])                               # flat underside
for j,l in enumerate(T): lock(*l,j)
# solid cap underneath so no scalp ever shows; it stops above the forehead and ears
b=len(V); na,nb=72,26
for i in range(nb+1):
    for k in range(na):
        th=360*k/na; tt=((th+180)%360)-180; lo=np.interp(abs(tt),[0,38,58,75,100,118,180],[1.672,1.668,1.645,1.640,1.636,1.612,1.600]); e0=np.arcsin(np.clip((lo-C[2])/CAP[2],-1,1)); e=np.pi/2*(1-i/nb)+e0*i/nb; d=np.array([np.sin(np.radians(th))*np.cos(e),-np.cos(np.radians(th))*np.cos(e),np.sin(e)]); p=C+d*capr(d)*.985; V.append(p); K.append((look(NA,p)[0]*.5,0,-.6))
for i in range(nb):
    for k in range(na): F.append([b+i*na+k,b+(i+1)*na+k,b+(i+1)*na+(k+1)%na,b+i*na+(k+1)%na])
V=np.array(V); mv=0
for i,p in enumerate(V):                                                          # keep every strand on top of the skin
    if p[2]>1.70: continue
    q,nn,_,d=body.find_nearest(Vector(p),.03)
    if q is None: continue
    h=(Vector(p)-q).dot(nn)
    if h<.0025: V[i]=np.array(q)+np.array(nn)*.0025; mv+=1
m=bpy.data.meshes.new('Hair'); m.from_pydata(V.tolist(),[],F); m.update(); mt=H.data.materials[0]; H.vertex_groups.clear(); H.data=m; m.materials.append(mt); H.vertex_groups.new(name='head').add(list(range(len(V))),1.,'REPLACE'); K=np.array(K,np.float32); c=m.attributes.new('shine','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[np.clip(K[:,0]/8+.5,0,1),np.clip(K[:,1]/4,0,1),np.clip(K[:,2]/4+.5,.1,1),np.ones(len(K))].astype(np.float32).ravel()); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True); print('strands',len(T),'points',len(V),'lifted off skin',mv)
