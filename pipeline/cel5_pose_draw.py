# Two-tone cel shading + few bold lines. python3 cel5_draw.py prefix view out.png
import sys,os,cv2,numpy as np,cairocffi as cairo
pre,out=sys.argv[1:3]; v='pose'; z=np.load(f'{pre}_{v}.npz'); id0=np.round(z['idv']).astype(int); A=z['a']>0.5; N=z['nsv'].astype(np.float32); P=z['pos'].astype(np.float32); C=z['cast'].astype(np.float32); Ld,D,rt,HA=z['L'],z['D'],z['rt'],z['HA']; R=z['R']; Cc=z['C']; F=float(z['F'])
H,W=A.shape; px=1579.
def proj(Q): q=(np.asarray(Q,float)-Cc)@R; return np.stack([W/2+q[...,0]/-q[...,2]*F*H,H/2-q[...,1]/-q[...,2]*F*H],-1)
hd=lambda p:HA[0]+np.asarray(p,float)@(HA[1:]-HA[0])
id0[~A]=-1
G=['none','neck','head','trap','scap','lat','pec','delt','bi','tri','fore','abs','obl','quad','ham','knee','calf','shin','hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC']; I={g:i for i,g in enumerate(G)}
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
PAL=dict(skin='#dcb193',skinS='#b08068',skinH='#f1d6bf',hair='#17171c',hairH='#59606f',hairL='#3d4250',short='#1d1e24',shortS='#121318',shortL='#3a3c46',eye='#ffffff',ink='#17100e',bg='#f1eee9')
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
skin=(id0>=0)&(id0<250); hair=(id0>=400)&(id0<500); eye=id0==350; shorts=(id0>=300)&(id0<302)
n,l,st,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8)); tiny=np.isin(l,[i for i in range(1,n) if st[i,4]<700]); hair|=tiny; skin&=~tiny; id0[tiny]=400
props=id0>=500; depth=np.where(A,-np.linalg.norm(P-Cc.astype(np.float32),axis=-1),-9)
# --- clean label map: blur each group's mask, winner takes the pixel
merge={I['scap']:I['lat'],I['ham']:I['ham'],I['knee']:I['knee'],I['none']:-5}
lab=id0.copy()
base=lab%100; 
for a,b in merge.items():
    if b>=0: lab[skin&(base==a)]+=b-a
SG=float(os.environ.get('SG','15')); best=np.zeros((H,W),np.float32); win=np.full((H,W),-1)
fine={I[k] for k in('hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC')}
for k in np.unique(lab[skin]):
    if k%100==0: continue
    w=g(skin&(lab==k),4 if k%100 in fine else SG); u=w>best; best[u]=w[u]; win[u]=k
win[~skin]=-1; bg_=win%100; bg_[win<0]=-1
# --- shading: smooth form shadow + cast shadow, hard edge
nl=(N@Ld.astype(np.float32)); nl[~A]=0
def fill(a,m,s): w=g(m,s); return np.where(m,g(a*m,s)/np.maximum(w,1e-4),0)
def clean(m,s,amin):
    m=(g(m,s)>0.5)
    for inv in(0,1):
        q=(m if not inv else ~m).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(q); small=np.isin(l,[i for i in range(1,n) if st[i,4]<amin]); m=np.where(small,bool(inv),m)
    return m
U=P@rt.astype(np.float32); LEGG=(P[...,2]<0.66)&~np.isin(bg_,[I[x] for x in('hand','f1','f2','f3','f4','thumb')])
def ext(a,m,s): w=g(m,s); return g(a*m,s)/np.maximum(w,1e-5)
def csmooth(m,s,amin):
    o=np.zeros((H,W),np.uint8); cs,h=cv2.findContours(cv2.copyMakeBorder(m.astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for c_,hh in zip(cs,h[0] if h is not None else []):
        if cv2.contourArea(c_)<amin: continue
        q=c_[:,0].astype(float)-2; n=len(q); k=int(min(s*3,n/2-1)); x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); pad=np.r_[q[-k:],q,q[:k]]; q=np.stack([np.convolve(pad[:,i],w,'valid') for i in(0,1)],1); cv2.fillPoly(o,[(q*16).astype(np.int32)],int(hh[3]<0),cv2.LINE_8,4)
    return o>0
TH=float(os.environ.get('TH','0.30')); sm=np.zeros((H,W),bool); PX=P[...,0]
HM=np.isin(bg_,[I['head'],I['ear']]); FI=np.isin(bg_,[I[x] for x in('hand','f1','f2','f3','f4','thumb')]); ARM=np.isin(bg_,[I[x] for x in('bi','tri','fore')])
FAR=(P[...,0]<-0.10)&(P[...,1]<-0.27)
parts=[(skin&~HM&~FI&~FAR,20,40),(skin&~HM&~FI&FAR,10,20),(HM,9,16),(FI,6,8)]
for m,s1,s2 in parts:
    if m.sum()<500: continue
    near=cv2.dilate(m.astype(np.uint8),np.ones((141,141),np.uint8))>0; f=ext(nl,m,s1); k=ext(np.clip(C,0,1.2),m,s1*.8); zok=(s1<20)|((P[...,2]>1.33)&(P[...,1]<-.25)&(P[...,2]>1.38)); q=near&((f<TH)|((k<0.17)&(f<0.80)&zok&(s1<25))); sm|=csmooth(q,s2,6000 if s1>10 else 900)&m
_k=W/1280
sm=np.where(FI,sm,csmooth(sm,16,1500))&skin; sm[int(375*_k):int(450*_k),int(684*_k):int(722*_k)]=False
_q=np.zeros((H,W),np.uint8); cv2.fillPoly(_q,[(np.array([(660,240),(700,225),(790,226),(764,250),(742,268),(730,292),(722,330),(700,330),(690,300)])*_k).astype(np.int32)],1); sm|=csmooth((_q>0),14,100)&skin
n,l,st,_=cv2.connectedComponentsWithStats(eye.astype(np.uint8)); big=l==1+st[1:,4].argmax(); skin|=eye&~big; id0[eye&~big]=I['head']; eye=csmooth(big,11,50)&(big|skin); skin&=~eye
HP=(P-HA[0].astype(np.float32))@np.linalg.inv((HA[1:]-HA[0])).astype(np.float32); sm|=csmooth(HM&(HP[...,2]>1.606)&(HP[...,1]<-0.02),12,300)&skin
Hv=(Ld+D); Hv/=np.linalg.norm(Hv); spec=fill(N@Hv.astype(np.float32),skin,6); hi=skin&(spec>float(os.environ.get('HI','0.985' if v!='back' else '0.9935')))&~sm&np.isin(bg_,[I['delt']]); hi=clean(hi,6,900)&skin&~sm
img=np.tile(hexc(PAL['bg']),(H,W,1)); cov=np.zeros((H,W),np.float32)
def put(m,c,s=0.9):
    global img
    a=g(m,s)[...,None]; img=img*(1-a)+hexc(c)*a
A2=np.where(cv2.dilate((hair|(np.isin(bg_,list(fine)))).astype(np.uint8),np.ones((25,25)))>0,g(A,1.5),g(A,5)); O=(A2>0.5)|A; ol=cv2.dilate(O.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
put(ol,PAL['ink'],0.9); put(skin,PAL['skin']); put(hi,PAL['skinH']); put(sm,PAL['skinS'])
ns=fill(nl,shorts,8); put(shorts,PAL['short']); ss=clean(shorts&(fill(nl,shorts,30)<0.22),14,9000)&shorts; ss&=(np.abs(P@rt.astype(np.float32))>0.075); put(ss,PAL['shortS'])
PR={500:('#c9ced6','#7d8590'),501:('#3b3f48','#24272e'),502:('#4a4e58','#2f323a'),503:('#3b3f48','#24272e')}
for k_,(c1,c2) in PR.items():
    m=id0==k_; put(m,c1); put(clean(m&(ext(nl,m,5)<0.42),4,300)&m,c2)
mb=id0==500; put(clean(mb&(ext(nl,mb,2)>0.93),2,60)&mb,'#ffffff')
put(hair,PAL['hair']); 
# one hair highlight: a broken band around the crown, cut by the locks
hs=[]
def blade(pts,wd,col):   # tapered hair stroke, clipped to the hair
    global img
    q=np.array(pts,float); t=np.linspace(0,1,120)[:,None]; q=(1-t)**2*q[0]+2*t*(1-t)*q[1]+t*t*q[2]; m=np.zeros((H,W),np.uint8)
    for i,(u,zz) in enumerate(q):
        f=t[i,0]; r=wd*np.sin(np.pi*min(1,f*0.93+0.07))**0.7/2; X_=proj(hd((.112,u,zz))); cv2.circle(m,(int(X_[0]*16),int(X_[1]*16)),int(max(1,r)*16),255,-1,cv2.LINE_AA,4)
    w=(m.astype(np.float32)/255*g(hair,0.8))[...,None]; img=img*(1-w)+hexc(col)*w
HF={'front':(( -.004,1.748),[(-.036,1.664),(.034,1.664),(-.088,1.640),(.090,1.645),(-.132,1.660),(.134,1.664)]),'34':((.0,1.748),[(-.058,1.668),(.012,1.664),(.066,1.655),(.106,1.640),(.142,1.660)]),
 'side':((-.010,1.748),[(-.088,1.664),(-.036,1.655),(.028,1.655),(.080,1.650),(.128,1.655),(.152,1.678)]),'pose':((-.010,1.748),[(-.088,1.664),(-.036,1.655),(.028,1.655),(.080,1.650),(.128,1.655)]),'back':((.0,1.740),[(-.034,1.585),(.036,1.590),(-.082,1.605),(.082,1.610),(-.130,1.655),(.132,1.660)])}[v]
for e in HF[1]:
    c0=HF[0]; st=(c0[0]+(e[0]-c0[0])*.28,c0[1]-abs(e[0])*.05); blade([st,(c0[0]+(e[0]-c0[0])*.92,c0[1]-(c0[1]-e[1])*.38),e],7.5,PAL['hairL'])
# one clean highlight: a crescent on the light side
hx={'front':-.052,'34':-.040,'side':-.070,'pose':-.060,'back':-.050}[v]
blade([(hx-.050,1.700),(hx-.010,1.735),(hx+.056,1.722)],24,PAL['hairH'])
def smooth0(q):
    t=np.linspace(0,len(q),120,endpoint=False); q=np.stack([np.interp(t,range(len(q)+1),np.r_[q[:,i],q[0,i]]) for i in(0,1)],1); w=np.hanning(17); w/=w.sum(); r=np.r_[q[-8:],q,q[:8]]; return np.stack([np.convolve(r[:,i],w,'valid') for i in(0,1)],1)
def earp(p,EC=eval(os.environ.get('EARC','(696,205)')),k=930,rot=32):
    p=np.array(p,float)-[.009,1.597]; t=np.radians(rot); x,y=p[:,0]*k*.92,-p[:,1]*k; return np.stack([EC[0]+x*np.cos(t)+y*np.sin(t),EC[1]-x*np.sin(t)+y*np.cos(t)],1)
EO=[(-.013,1.600),(-.007,1.620),(.006,1.633),(.022,1.632),(.032,1.618),(.031,1.600),(.021,1.582),(.012,1.566),(.001,1.558),(-.009,1.562),(-.012,1.576)]; EI=[(-.003,1.604),(.004,1.618),(.016,1.621),(.022,1.612),(.018,1.599),(.009,1.590),(.004,1.578),(-.003,1.580),(-.001,1.592)]
put(cv2.dilate(HM.astype(np.uint8)*0,None)>0,PAL['skin'])
ez=np.isin(bg_,[I['ear']]); put(cv2.dilate(ez.astype(np.uint8),np.ones((9,9)))>0,PAL['skinS'])
for q,cl in((EO,'skin'),(EI,'skinS')):
    m=np.zeros((H,W),np.uint8); e=earp(q)*W/1280; cv2.fillPoly(m,[(smooth0(e)*16).astype(np.int32)],1,cv2.LINE_8,4); put((m>0)&skin,PAL[cl])
put(eye,PAL['eye'],0.7)
# --- line work
S=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S); c.set_line_cap(1); c.set_line_join(1)
def smooth(q,s):
    q=np.asarray(q,float); n=len(q)
    if n<5: return q
    k=int(s*3); s=min(s,n/5); k=min(k,n-1); pad=np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]; x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); return np.stack([np.convolve(pad[:,i],w,'valid') for i in(0,1)],1)
def stroke(q,w,t0=0.22,t1=0.22,m0=0.12):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; 
    if d[-1]<4: return
    n=max(3,int(d[-1]/2)); u=np.linspace(0,d[-1],n); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1); t=u/d[-1]
    ww=w*np.minimum(1,np.minimum(m0+(1-m0)*np.sin(np.clip(t/max(t0,1e-3),0,1)*np.pi/2),m0+(1-m0)*np.sin(np.clip((1-t)/max(t1,1e-3),0,1)*np.pi/2)))
    T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; L=np.r_[q+M,(q-M)[::-1]]
    c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.set_source_rgba(1,1,1,1); c.fill()
    for i in(0,-1): c.arc(*q[i],max(.3,ww[i]/2),0,7); c.fill()
def border(a,b,w,minlen=60,trim=(0,0),s=16,zr=None,xr=None,**k):
    ka=np.isin(win,a); kb=np.isin(win,b).astype(np.uint8); kb=cv2.dilate(kb,np.ones((7,7),np.uint8))>0
    cs,_=cv2.findContours(ka.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for q in cs:
        q=q[:,0]; f=kb[q[:,1],q[:,0]].copy()
        if zr: zz=0.895+(H/2-q[:,1])/px; f&=(zz>zr[0])&(zz<zr[1])
        if xr: uu=(q[:,0]-W/2)/px; f&=(uu>xr[0])&(uu<xr[1])
        if not f.any(): continue
        if not f.all(): r=np.where(~f)[0][0]; q=np.roll(q,-r,0); f=np.roll(f,-r)
        # bridge short gaps
        i=0
        while i<len(f):
            if f[i]:
                j=i
                while j<len(f) and (f[j] or f[j:j+14].any()): j+=1
                seg=q[i:j]; L=len(seg)
                if L>minlen: seg=seg[int(L*trim[0]):L-int(L*trim[1])]; stroke(smooth(seg,s),w,**k)
                i=j
            else: i+=1
def L_(n): return [I[n],I[n]+100]
BW=float(os.environ.get('BW','9'))
# occlusion contours: depth steps (arm over torso, chin over neck, leg over leg, fingers)
dm=np.where(A,depth,-9).astype(np.float32); dl=cv2.dilate(dm,np.ones((3,3),np.uint8)); step=(dl-dm)
step=np.where(shorts,cv2.dilate(np.where(skin,dm,-9).astype(np.float32),np.ones((3,3),np.uint8))-dm,step)
occ=A&(step>float(os.environ.get('OC','0.018' if v=='side' else '0.012')))&(step<5)&~hair&~props
if v=='side': occ&=~((((P[...,2]>1.40)&(P[...,2]<1.53))|(P[...,2]<0.66))&skin)
if v=='34': occ&=~(skin&(P[...,2]<0.66)&((P@rt.astype(np.float32))>0.06))
n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(occ.astype(np.uint8),np.ones((3,3),np.uint8))); occ&=np.isin(l,[i for i in range(1,n) if st[i,4]>900])
_k=W/1280; occ[int(330*_k):int(424*_k),int(700*_k):int(775*_k)]=False
from skimage.morphology import skeletonize
sk=skeletonize(g(cv2.dilate(occ.astype(np.uint8),np.ones((15,15),np.uint8)),3)>0.5); nb=cv2.filter2D(sk.astype(np.uint8),-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_CONSTANT)-sk
bp=sk&(nb>2); br=sk&~(cv2.dilate(bp.astype(np.uint8),np.ones((3,3),np.uint8))>0); n,l,st,_=cv2.connectedComponentsWithStats(br.astype(np.uint8),connectivity=8); ends=np.unique(l[br&(nb<=1)]); kill=[i for i in range(1,n) if st[i,4]<60 and i in set(ends.tolist())]; sk&=~np.isin(l,kill) | (l==0)
occ=g(cv2.dilate(sk.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),2.5)>0.45
# muscle borders (major groups only)
border(L_('toeB'),L_('toes')+L_('toeC'),BW*.6,14,s=4); border(L_('toes'),L_('toeC'),BW*.55,10,s=3)
if 0: border(L_('ear'),L_('head')+L_('neck')+[I['trap']],BW*.75,40,s=7,t0=.2,t1=.3)
# hand-placed feature lines: 3D points projected, only drawn where that surface is what you see
def feat(pts,w,tol=0.05,s=14,**k):
    pts=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=np.linspace(0,d[-1],max(8,int(d[-1]*px/2))); Q=np.stack([np.interp(u,d,pts[:,i]) for i in range(3)],1)
    xy=proj(Q); xy=smooth(xy,s); ok=[]
    for (x,y),q in zip(xy,Q):
        X,Y=int(x),int(y); ok.append(0<=X<W and 0<=Y<H and skin[Y,X] and abs(depth[Y,X]+np.linalg.norm(q-Cc))<tol)
    ok=np.array(ok); i=0
    while i<len(ok):
        if ok[i]:
            j=i
            while j<len(ok) and ok[j]: j+=1
            if j-i>14: stroke(xy[i:j],w,**k)
            i=j
        else: i+=1
def f2(pts,w,on=None,s=16,**k):   # points in the view plane: (sideways, height) metres
    pts=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; u=np.linspace(0,d[-1],max(8,int(d[-1]))); q=np.stack([np.interp(u,d,pts[:,i]) for i in(0,1)],1); xy=smooth(q*W/1280,s); stroke(xy,w,**k)
exec(open('features_pose.py').read())
S.flush(); a=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,S.get_stride())[:,:W].astype(np.float32)/255
a*=skin|eye; a=np.maximum(a,g(occ&~hair,0.8))
# outer outline: even, slightly heavier
A2=np.where(cv2.dilate((hair|(np.isin(bg_,list(fine)))).astype(np.uint8),np.ones((25,25)))>0,g(A,1.5),g(A,5)); O=A2>0.5; ol=cv2.dilate(O.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
def edge(m,r): m=m.astype(np.uint8); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)); return (cv2.dilate(m,k)>0)&~(m>0)
a=np.maximum(a,g(edge(hair,9)&A,0.8)); a=np.maximum(a,g(edge(shorts,9)&A&~hair&~props,0.8)); pe=np.zeros((H,W),bool)
for k_ in PR: pe|=edge(id0==k_,7)&A&~skin&~hair
pe|=edge(skin,9)&props; a=np.maximum(a,g(pe,0.8)); a=np.maximum(a,g(edge(eye,7)&skin,0.8)*.9)
exec(open('cutaway5.py').read()); o=g(ol,0.9)*(1-g(A,0.7))
img=img*(1-a[...,None])+hexc(PAL['ink'])*a[...,None]; o=o[...,None]; base_=np.tile(hexc(PAL['bg']),(H,W,1)); pass
# inner hair lines (between locks) in a soft grey so it never becomes a blob; waistband + shorts seam
def idline(m,ids,col,r):
    global img
    q=np.where(m,ids,-1).astype(np.float32); e=(cv2.dilate(q,np.ones((3,3)))!=cv2.erode(q,np.ones((3,3))))&(cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0); e=g(cv2.dilate(e.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))),1.6)>0.45; w=g(e,0.8)[...,None]; img=img*(1-w)+hexc(col)*w
idline(shorts,id0,PAL['shortL'],3) if 0 else None
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8))
al=g(ol,0.9); cv2.imwrite(out.replace('.png','_cut.png'),np.dstack([np.clip(img,0,255),al*255]).astype(np.uint8))
