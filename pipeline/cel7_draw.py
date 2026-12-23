# v7: sharp manga ink. python3 cel7_draw.py view out.png   (all shapes are cairo polygons; coordinates are (sideways, height) metres on the v5 body, then stretched to the v7 proportions)
import sys,os,cv2,numpy as np,cairocffi as cairo
from skimage.morphology import skeletonize
v,out=sys.argv[1:3]; z=np.load(f'/tmp/v7_{v}.npz'); D,rt=z['D'],z['rt']; W,H=1500,3000; px0=H/1.90; px=H/1.98; CZ=.935; SX=.94
KZ=np.array([-.1,0,.45,.9,1.20,1.47,1.95]); FZ=np.array([-.109,0,.500,.985,1.292,1.560,1.560+.48*.93]); CZV=lambda q:np.interp(q,KZ,FZ)
# ---- taller, sleeker: resample every pass
Y=np.interp(CZ+(H/2-np.arange(H))/px,FZ,KZ); sy=(H/2-(Y-.895)*px0).astype(np.float32); sx=((np.arange(W)-W/2)/px/SX*px0+W/2).astype(np.float32); MX,MY=np.meshgrid(sx,sy)
rn=lambda a:cv2.remap(a,MX,MY,cv2.INTER_NEAREST,borderValue=-1 if a.ndim==2 else 0); rl=lambda a:cv2.remap(a,MX,MY,cv2.INTER_LINEAR)
A=cv2.remap((z['a']>.5).astype(np.float32),MX,MY,cv2.INTER_LINEAR)>.5; idv=np.round(rn(z['idv'])).astype(int); P=rn(z['pos']); N5,N4,N1=[rl(z[k]) for k in('nsv','n40','n10')]
A&=~((v=='side')&(P[...,0]<.045)&(P[...,2]<.66)); idv[~A]=-1; bg=np.where((idv>=0)&(idv<250),idv%100,-1); U=(np.arange(W)[None,:]-W/2)/px/SX*np.ones((H,1)); Z=Y[:,None]*np.ones((1,W))
G=['none','neck','head','trap','scap','lat','pec','delt','bi','tri','fore','abs','obl','quad','ham','knee','calf','shin','hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC']; I={g:i for i,g in enumerate(G)}
isin=lambda *n:np.isin(bg,[I[k] for k in n]); FING=('f1','f2','f3','f4','thumb'); HAND=('hand',)+FING
rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
PAL=dict(skin='#dcb193',sh='#94665f',blk='#141117',hair='#141419',hairM='#343a49',hairH='#6a7386',short='#1b1c23',shortD='#0e0e13',shortL='#3b3f4d',eye='#ffffff',ink='#150d0d',bg='#f1eee9')
def P2(p): p=np.asarray(p,float).reshape(-1,2); return np.stack([W/2+p[:,0]*SX*px,H/2-(CZV(p[:,1])-CZ)*px],1)
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def ext(a,m,s): w=g(m,s); return g(a*m,s)/np.maximum(w,1e-5)
def rdp(q,e,c): return cv2.approxPolyDP(np.asarray(q,np.float32).reshape(-1,1,2),e,c)[:,0].astype(float)
def resamp(q,step=2.,c=False):
    if c: q=np.r_[q,q[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(4,int(d[-1]/step)); u=np.linspace(0,d[-1],n,endpoint=not c); return np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)
def gs(q,s,c=False):
    n=len(q); k=int(min(3*s,n-1))
    if k<1: return q
    x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); pad=np.r_[q[-k:],q,q[:k]] if c else np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]; return np.stack([np.convolve(pad[:,i],w,'valid') for i in(0,1)],1)
def polys(m,eps,soft,amin,pre=3):          # mask -> long straights with tight, planar corners
    cs,_=cv2.findContours(cv2.copyMakeBorder(m.astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for c_ in cs:
        if cv2.contourArea(c_)<amin: continue
        e,s,p=(eps(c_),soft,pre) if callable(eps) else (eps,soft,pre); q=gs(c_[:,0]-2.,p,True); q=rdp(q,e,True)
        if len(q)>2: o.append(gs(resamp(q,2,True),s,True) if s else q)
    return o
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S); c.set_line_join(0); c.set_miter_limit(9); c.set_fill_rule(1)
def path(Q,off=(0,0)):
    for q in Q:
        q=np.asarray(q)+off; c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
def fill(Q,col,a=1): path(Q); c.set_source_rgba(*rgb(PAL[col]),a); c.fill()
def clip(Q): c.save(); path(Q); c.clip()
OW=float(os.environ.get('OW','6.5'))         # thinnest outline; the side away from the light swells to about twice that
def outline(Q,w=1.0):
    c.set_source_rgba(*rgb(PAL['ink'])); path(Q); c.set_line_width(2*OW*w*.62); c.stroke(); k=OW*w*.62; path(Q,(k,k*.8)); c.fill(); path(Q,(k,k*.8)); c.set_line_width(OW*w*.7); c.stroke()
def ink(q,w,a=.5,b=.5,lo=.10):               # pen stroke: swells through the middle, lifts off to a point; a/b=0 means it starts on another line
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    if d[-1]<8: return
    n=max(8,int(d[-1]/1.5)); u=np.linspace(0,d[-1],n); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1); t=u/d[-1]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    f=lambda x:np.clip(x,0,1)**.8; ww=w*np.ones(n)*(1 if not a else lo+(1-lo)*f(t/a))*(1 if not b else lo+(1-lo)*f((1-t)/b)); M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; L=np.r_[q+M,(q-M)[::-1]]; c.set_source_rgba(*rgb(PAL['ink'])); c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.set_fill_rule(0); c.fill(); c.set_fill_rule(1)
def ln(pts,w,a=.5,b=.5,soft=5): q0=P2(pts); q=gs(resamp(q0,2),soft); q[0],q[-1]=q0[0],q0[-1]; ink(q,w,a,b)
def pj(x,y,zz): return (float(np.dot((x,y,zz),rt)),zz)
def shape(pts,bow=0.,soft=0):                # hand-cut polygon; bow bends each edge a little so it isn't dead straight
    q=P2(pts); o=[]
    for a,b in zip(q,np.roll(q,-1,0)):
        d=b-a; nrm=np.array([d[1],-d[0]]); m=(a+b)/2+nrm*bow; t=np.linspace(0,1,14)[:-1,None]; o.append((1-t)**2*a+2*t*(1-t)*m+t*t*b)
    q=np.concatenate(o); return gs(resamp(q,2,True),soft,True) if soft else q
# ---- face profile: brow, nose, lips, chin cut by hand
exec(open('face7.py').read())
def pmask(Q): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q*16).astype(np.int32) for q in Q],1,cv2.LINE_8,4); return m>0
if PROF is not None:
    zone=(U<PROF[0])&(Z>PROF[1])&(Z<PROF[2]); pm=pmask([shape(PROF[3])]); A=np.where(zone,pm,A)
if FACE is not None:                           # slimmer neck, then the hand-cut face (cheekbone, tapered jaw, narrow chin) in front of it
    nw=np.interp(Z,[1.458,1.475,1.490,1.505,1.520,1.545,1.60],[.30,.127,.090,.066,.054,.048,.048]); hz=(Z>1.458)&(Z<1.62)
    A=np.where(hz,(A&((np.abs(U)<nw)|isin('ear')))|(pmask([shape(FACE)]) if len(FACE) else A&(Z>1.565)),A)
if v=='side':
    lo=(Z<.66)&(Z>.05); k=cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))>0; A=np.where(lo,k,A); k=cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8))>0; A=np.where(Z<.22,k,A)
A0=cv2.morphologyEx(np.pad(A,20).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))[20:-20,20:-20]>0
n,l,s_,_=cv2.connectedComponentsWithStats((~A0).astype(np.uint8)); A0|=np.isin(l,[i for i in range(1,n) if s_[i,4]<5000]); n,l,s_,_=cv2.connectedComponentsWithStats(A0.astype(np.uint8)); A0&=np.isin(l,[i for i in range(1,n) if s_[i,4]>20000]); A&=A0
fineM=(isin(*HAND)|isin('foot','toeB','toes','toeC')); nf=cv2.dilate(fineM.astype(np.uint8),np.ones((21,21),np.uint8))>0; hd=(Z>1.50)&(np.abs(U)<.14)
def cont(m,e0=6.5,s0=3.5,amin=700):          # contour, coarse planes on the body, finer on hands, feet and face
    cs,_=cv2.findContours(cv2.copyMakeBorder(m.astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for c_ in cs:
        if cv2.contourArea(c_)<amin: continue
        q=c_[:,0]-2; xi=np.clip(q,0,[W-1,H-1]); f=np.where(hd[xi[:,1],xi[:,0]],2,np.where(nf[xi[:,1],xi[:,0]],1,0)); ch=np.where(f!=np.roll(f,1))[0]; q=q.astype(float)
        if len(ch)==0: o.append(gs(resamp(rdp(gs(q,3,True),e0 if f[0]==0 else 2.6,True),2,True),s0,True)); continue
        q=np.roll(q,-ch[0],0); f=np.roll(f,-ch[0]); ch=np.r_[np.where(f!=np.roll(f,1))[0],len(q)]; pr=[]
        for a,b in zip(ch[:-1],ch[1:]):
            r=np.r_[q[a:b],q[[b%len(q)]]]; k=f[a]; r=gs(r,(6,2.5,1.5)[k]) if len(r)>20 else r; r=rdp(r,(e0,2.4,1.6)[k],False); r=resamp(r,2); pr.append(gs(r,(s0,2,.8)[k])[:-1] if len(r)>8 else r[:-1])
        o.append(np.concatenate(pr))
    return o
BODY=cont(A0)
# ---- light: hard key from the upper left, tighter normals so the shadow edge follows the muscles
L=D*.34-rt*.66+np.array([0,0,.67]); L/=np.linalg.norm(L); f4=N4@L; f5=N5@L; f1=N1@L; ff=.55*f4+.45*f5; ff[~A]=0
arm=isin('delt','bi','tri','fore',*HAND); sg=np.where(A,np.where(P@rt>0,1,-1),0)
def blobs(q,m,amin):                        # no freckles: small islands and small holes are absorbed
    q=q.copy()
    for val in(True,False):
        n,l,s_,_=cv2.connectedComponentsWithStats(((q==val)).astype(np.uint8)); inn=np.bincount(l[m&(q==val)],minlength=n); q[np.isin(l,[i for i in range(1,n) if inn[i]<amin])]=not val
    return q
def shade(m,fld,s,th,eps,soft,amin): e=ext(np.where(m,fld,0),m,s); near=cv2.dilate(m.astype(np.uint8),np.ones((25,25),np.uint8))>0; return polys(blobs(near&(e<th),m,amin),eps,soft,400,5)
exec(open('shade7.py').read())
# ---------------- paint
c.set_source_rgba(*rgb(PAL['bg'])); c.paint()
outline(BODY); fill(BODY,'skin'); clip(BODY)
for m,Q in SHADE:                             # each part keeps its shadow inside itself
    c.save(); path(polys(cv2.dilate((m).astype(np.uint8),np.ones((5,5),np.uint8))>0,1.5,0,100,1)); c.clip(); fill(Q,'sh'); c.restore()
for q in LIT: fill([q],'skin')
for q in MID: fill([q],'sh')
for q in BLK: fill([q],'blk')
# ---- contour lines where one form passes in front of another
dep=np.where(A,P@D,-9).astype(np.float32); st=cv2.dilate(dep,np.ones((3,3),np.uint8))-dep; occ=A&(st>(.018 if v=='side' else .011))&(st<5)&(Z<1.47)&(Z>.03)&~((Z>.64)&(Z<.93)&~isin(*HAND,'fore'))
if v=='side': occ&=~((Z>1.38)|(Z<.66))
if v=='34': occ&=~((Z<.66)&(U>.06))
n,l,s_,_=cv2.connectedComponentsWithStats(cv2.dilate(occ.astype(np.uint8),np.ones((3,3),np.uint8))); occ&=np.isin(l,[i for i in range(1,n) if s_[i,4]>700])
def trace(sk,minlen):
    pts=set(map(tuple,np.argwhere(sk))); N8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]; o=[]
    while pts:
        def bfs(s0):
            pv={s0:None}; k=[s0]
            for p in k:
                for d in N8:
                    r=(p[0]+d[0],p[1]+d[1])
                    if r in pts and r not in pv: pv[r]=p; k.append(r)
            return k,pv
        a,_=bfs(next(iter(pts))); b,pv=bfs(a[-1]); q=[b[-1]]
        while pv[q[-1]] is not None: q.append(pv[q[-1]])
        if len(q)>minlen: o.append(np.array(q,float)[:,::-1])
        for p in q:
            for a in range(-6,7):
                for b in range(-6,7): pts.discard((p[0]+a,p[1]+b))
    return o
dist=cv2.distanceTransform(A0.astype(np.uint8),cv2.DIST_L2,5)
for q in trace(skeletonize(g(cv2.dilate(occ.astype(np.uint8),np.ones((13,13),np.uint8)),3)>.5),60):
    k=nf[int(q[len(q)//2][1]),int(q[len(q)//2][0])]; q=gs(resamp(rdp(gs(q,4),2 if k else 6,False),2),2 if k else 4); en=[0 if dist[int(np.clip(e[1],0,H-1)),int(np.clip(e[0],0,W-1))]<26 else .3 for e in(q[0],q[-1])]; ink(q,OW*(1.0 if k else 1.35),*en)
def fingers():
    win=np.where(isin(*FING,'toeB','toes','toeC','hand'),idv,-1)
    for a,b in(('f1','f2'),('f2','f3'),('f3','f4'),('toeB','toes'),('toeB','toeC'),('toes','toeC')):
        for o in(0,100):
            ka=win==I[a]+o; kb=cv2.dilate((win==I[b]+o).astype(np.uint8),np.ones((7,7),np.uint8))>0; cs,_=cv2.findContours(ka.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
            for q in cs:
                q=q[:,0]; f=kb[q[:,1],q[:,0]]
                if not f.any() or f.all(): continue
                r=np.where(~f)[0][0]; q=np.roll(q,-r,0); f=np.roll(f,-r); i=0
                while i<len(f):
                    if f[i]:
                        j=i
                        while j<len(f) and (f[j] or f[j:j+14].any()): j+=1
                        if j-i>26 and Z[int(q[i:j,1].mean()),0]>.014: ink(gs(resamp(rdp(gs(q[i:j].astype(float),4),4,False),2),3),OW*.62,.4,.4)
                        i=j
                    else: i+=1
fingers()
T2=OW*1.15; T3=OW*.68; exec(open('lines7.py').read()); c.restore()
# ---- shorts, then any hand that hangs in front of them
fill([shape([(-.05,.71),(.05,.71),(.03,.645),(-.045,.645)])],'blk') if v!='side' else None; sq=[shape(SHORTS,0,1.2)]; outline(sq); fill(sq,'short'); clip(sq)
for q in SFOLD: fill([shape(q)],'shortD')
for q in SLITE: fill([shape(q)],'shortL')
c.restore()
HM=isin(*HAND,'fore')&(Z<1.16)&(((v=='34')&(U>.1))|(v=='side')|((v in('front','back'))))
if HM.any():
    hq=cont(cv2.morphologyEx(HM.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0); wr=pmask(sq)
    ov=wr&HM
    if ov.sum()>300:                          # repaint only the part of the hand that covers cloth
        c.push_group(); outline(hq,.95); fill(hq,'skin'); clip(hq)
        for m,Q in SHADE:
            if m is ARMM: fill(Q,'sh')
        fingers(); c.restore(); c.pop_group_to_source(); pt=c.get_source(); c.save(); path(polys(cv2.dilate(ov.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))>0,2,0,100,1)); c.clip(); c.set_source(pt); c.paint(); c.restore()
# ---- head: ears, eyes, hair
for q in EARS: outline([shape(q[0],0,2)],.7) if q[2] else None; fill([shape(q[0],0,2)],q[1])
for q in EARL: ln(q,T3,.3,.5,3)
for q in FBLK: fill([shape(q)],'hair')
for q in EYES: e=[shape(q)]; fill(e,'eye'); path(e); c.set_source_rgba(*rgb(PAL['ink'])); c.set_line_width(3); c.stroke()
hq=[shape(HAIR,.045)]; outline(hq,.7); fill(hq,'hair'); clip(hq)
for q in HMID: fill([shape(q,.03)],'hairM')
for q in HHI: fill([shape(q,.03)],'hairH')
c.restore()
S.flush(); a=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3]; cv2.imwrite(out,a)
