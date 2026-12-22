# v6 inking: three fixed line weights, straight-into-curve strokes, graphic shadow shapes. python3 cel6_draw.py prefix view out.png
import sys,os,cv2,numpy as np,cairocffi as cairo
pre,v,out=sys.argv[1:4]; z=np.load(f'{pre}_{v}.npz'); id0=np.round(z['idv']).astype(int); A=z['a']>0.5; N=z['nsv'].astype(np.float32); P=z['pos'].astype(np.float32); C=z['cast'].astype(np.float32); Ld,D,rt,Hm=z['L'],z['D'],z['rt'],float(z['H'])
A=A&~((v=='side')&(P[...,0]<0.045)&(P[...,2]<0.66)); H,W=A.shape; px=H/Hm; r0=int(H/2+(.895-.66)*px); r1=int(H/2+(.895-.2)*px); A[r0:r1]=cv2.morphologyEx(A[r0-60:r1+60].astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))[60:-60]>0; id0[~A]=-1
_k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)); _A=np.pad(A,30); _A=cv2.morphologyEx(_A.astype(np.uint8),cv2.MORPH_CLOSE,_k)[30:-30,30:-30]>0
_n,_l,_s,_=cv2.connectedComponentsWithStats((~_A).astype(np.uint8)); _A|=np.isin(_l,[i for i in range(1,_n) if _s[i,4]<9000]); _A=np.where((np.arange(H)[:,None]>H/2-(1.70-.895)*px)&(np.arange(H)[:,None]<H/2-(1.44-.895)*px),cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))>0,_A); GAP=_A&~A
if GAP.any():
    _d,_ix=cv2.distanceTransformWithLabels((~A).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(A); m_=np.zeros(_ix.max()+1,int); m_[_ix[A]]=np.arange(len(ys)); j=m_[_ix[GAP]]
    for arr in(id0,N,P,C): arr[GAP]=arr[ys[j],xs[j]]
    A=_A
G=['none','neck','head','trap','scap','lat','pec','delt','bi','tri','fore','abs','obl','quad','ham','knee','calf','shin','hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC']; I={g:i for i,g in enumerate(G)}
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
PAL=dict(skin='#dcb193',skinS='#b08068',skinH='#f1d6bf',hair='#17171c',hairH='#59606f',hairL='#3d4250',short='#1d1e24',shortS='#121318',shortL='#3a3c46',eye='#ffffff',ink='#17100e',bg='#f1eee9')
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
skin=(id0>=0)&(id0<250); hair=id0>=400; eye=id0==350; shorts=(id0>=300)&(id0<302)
n,l,st,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8)); tiny=np.isin(l,[i for i in range(1,n) if st[i,4]<700]); hair|=tiny; skin&=~tiny; id0[tiny]=400
_h=cv2.morphologyEx(hair.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))>0; _h&=skin; hair|=_h; skin&=~_h; id0[_h]=400
if v in('34','side'):
    n,l,st,ce=cv2.connectedComponentsWithStats(eye.astype(np.uint8)); far=[i for i in range(1,n) if v=='side' or ce[i][0]<W/2-.030*px]; e_=np.isin(l,far)&eye; dx=16 if v=='34' else 11
    e2=np.roll(e_,dx,1)&(skin|e_); n_,l_,s_,_c=cv2.connectedComponentsWithStats(e2.astype(np.uint8)); e2=(l_==1+int(np.argmax(s_[1:,4]))) if n_>1 else e2; ee=np.argwhere(e2)[:,::-1].astype(np.int32); hm=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(hm,cv2.convexHull(ee),1); e2=(hm>0)&(skin|e_|hair); hair&=~e2; skin|=e_; eye&=~e_; eye|=e2; skin&=~e2; id0[e_]=I['head']; id0[e2]=350
depth=np.where(A,P@D.astype(np.float32),-9)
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
parts=[(skin&LEGG&(PX>0),26,34),(skin&LEGG&(PX<=0),26,34),(skin&~LEGG&(P[...,2]<1.465),24,46),(skin&(P[...,2]>=1.465),9,16)]
for m,s1,s2 in parts:
    if m.sum()<500: continue
    near=cv2.dilate(m.astype(np.uint8),np.ones((141,141),np.uint8))>0; f=ext(nl,m,s1); k=ext(np.clip(C,0,1.2),m,s1*.8); zok=(P[...,2]>1.38) if s1<30 else False; q=near&((f<TH)|((k<0.17)&(f<0.80)&zok&(s1<25))); sm|=csmooth(q,s2,(26000 if s1>22 else 12000) if s1>10 else 2500)&m
sm|=csmooth(skin&(P[...,2]>1.606)&(P[...,1]<-0.03),12,300)&skin
nb_=(P[...,2]>1.40)&(P[...,2]<1.500)&skin; q_=csmooth(sm&(P[...,2]>1.36),30,800); sm=np.where(nb_,q_,sm)&skin
Hv=(Ld+D); Hv/=np.linalg.norm(Hv); spec=fill(N@Hv.astype(np.float32),skin,6); hi=skin&(spec>float(os.environ.get('HI','0.972' if v!='back' else '0.9935')))&~sm&np.isin(bg_,[I['delt']]); hi=clean(hi,6,900)&skin&~sm
# ================= graphic shadows
def P2(u,zz): return (W/2+u*px,H/2-(zz-.895)*px)
def rdp(q,eps,closed): return cv2.approxPolyDP(np.asarray(q,np.float32).reshape(-1,1,2),eps,closed)[:,0].astype(float)
def resamp(q,step=2.0,closed=False):
    if closed: q=np.r_[q,q[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(4,int(d[-1]/step)); u=np.linspace(0,d[-1],n,endpoint=not closed); return np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)
def gs(q,s,closed=False):      # s in samples
    n=len(q); k=int(min(3*s,n-1)); 
    if k<1: return q
    x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); pad=np.r_[q[-k:],q,q[:k]] if closed else np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]; return np.stack([np.convolve(pad[:,i],w,'valid') for i in(0,1)],1)
def facet(m,eps,r,amin):       # long straights, tight corners
    o=np.zeros((H,W),np.uint8); cs,h=cv2.findContours(cv2.copyMakeBorder(m.astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for c_,hh in zip(cs,h[0] if h is not None else []):
        if cv2.contourArea(c_)<amin: continue
        q=rdp(c_[:,0]-2.,eps,True); 
        if len(q)<3: continue
        q=gs(resamp(q,2,True),r,True); cv2.fillPoly(o,[(q*16).astype(np.int32)],int(hh[3]<0),cv2.LINE_8,4)
    return o>0
def spread(m,dom,s=24): return m|(~dom&(g(m,s)/np.maximum(g(dom,s),1e-4)>.5)&(cv2.dilate(dom.astype(np.uint8),np.ones((61,61),np.uint8))>0))
fineM=np.isin(bg_,list(fine)); smallz=skin&(P[...,2]>1.46)|(skin&np.isin(bg_,[I[x] for x in('hand','f1','f2','f3','f4','thumb')]))
sE=spread(sm,skin); big=facet(sE,15,5,5000); lit=facet(sE,6,3,1200); sm=np.where(smallz,lit,big)&skin
def shp(pts,val=True,on=None):
    global sm
    k=np.zeros((H,W),np.uint8); q=gs(resamp(np.array([P2(*p) for p in pts]),2,True),3,True); cv2.fillPoly(k,[(q*16).astype(np.int32)],1,cv2.LINE_8,4); k=(k>0)&skin&~np.isin(bg_,[I[x] for x in('hand','f1','f2','f3','f4','thumb')])
    if on is not None: k&=on
    sm=(sm|k) if val else (sm&~k)
exec(open('shadows6.py').read())
hi=facet(hi,7,3,500)&skin&~sm
# ================= silhouette polygon: hand-cut straights on the body, sharp points on the hair
nearH=cv2.dilate(hair.astype(np.uint8),np.ones((9,9),np.uint8))>0; hz_=P[...,2]
nearF=cv2.dilate((fineM&((hz_<.2)|((hz_>.66)&(hz_<1.05)))).astype(np.uint8),np.ones((31,31),np.uint8))>0
hd_=np.isin(bg_,[I['head'],I['ear']]); nearE=cv2.dilate(hd_.astype(np.uint8),np.ones((9,9),np.uint8))>0
SPEC={0:(5.0,9),1:(2.2,3),2:(3.0,.01),3:(3.0,5)}      # zone: (simplify px, corner softness)
def zone(x,y): x=min(max(int(x),0),W-1); y=min(max(int(y),0),H-1); return 2 if nearH[y,x] else 1 if nearF[y,x] else 3 if nearE[y,x] else 0
def runs(q,f):                 # split closed contour into (flag, points) runs
    n=len(q); ch=np.where(f!=np.roll(f,1))[0]
    if len(ch)==0: return [(f[0],q,True)]
    q=np.roll(q,-ch[0],0); f=np.roll(f,-ch[0]); ch=np.r_[np.where(f!=np.roll(f,1))[0],n]; return [(f[a_],q[a_:min(b_+1,n)] if b_<n else np.r_[q[a_:],q[:1]],False) for a_,b_ in zip(ch[:-1],ch[1:])]
def denoise(f,k=25):           # majority filter on circular labels
    n=len(f); k=min(k,n//4); out_=f.copy(); best_=np.zeros(n)
    for v_ in np.unique(f): w=np.convolve(np.r_[(f==v_)[-k:],(f==v_),(f==v_)[:k]].astype(float),np.ones(2*k+1),'valid'); u=w>best_; best_[u]=w[u]; out_[u]=v_
    return out_
def hairline(q,cl):
    q=gs(q,2.0,cl) if len(q)>12 else q; v=rdp(q,3.2,cl); 
    m=[v[0]]; i=1
    while i<len(v):                       # merge the two corners of a snipped tip into one point
        if np.linalg.norm(v[i]-m[-1])<30 and 1<=i<len(v)-1 and len(m)>1:
            a_,b_=m[-1],v[i]; d1=a_-m[-2]; d1/=np.linalg.norm(d1)+1e-6; d2=b_-v[i+1]; d2/=np.linalg.norm(d2)+1e-6
            if d1@d2>.05: e=(d1+d2)/np.linalg.norm(d1+d2); m[-1]=(a_+b_)/2+e*12; i+=1; continue
        m.append(v[i]); i+=1
    v=np.array(m); i=1
    while 1<=i<len(v)-2:                  # a lock that ends in a flat cut (2-4 close corners): run both edges out to a point
        done=False
        for k in(3,2,1):
            if i+k+1>=len(v): continue
            a_,b_=v[i],v[i+k]; w_=np.linalg.norm(b_-a_); p_,n_=v[i-1],v[i+k+1]; l1,l2=np.linalg.norm(a_-p_),np.linalg.norm(n_-b_); d1=(a_-p_)/(l1+1e-6); d2=(b_-n_)/(l2+1e-6)
            if w_<46 and min(l1,l2)>max(18,w_*.8) and max(l1,l2)>w_*1.5 and d1@d2>.2 and d1[1]>.3 and d2[1]>.3 and v[i:i+k+1,1].min()>max(p_[1],n_[1]):
                e=(d1+d2)/np.linalg.norm(d1+d2); v=np.r_[v[:i],[(a_+b_)/2+e*max(w_*.9,14)],v[i+k+1:]]; done=True; break
        i+=1
    n=len(v); 
    if n<4: return v
    cor=[]
    for i in range(n):
        if not cl and i in(0,n-1): cor.append(i); continue
        a_,b_=v[i-1]-v[i],v[(i+1)%n]-v[i]; ca=a_@b_/(np.linalg.norm(a_)*np.linalg.norm(b_)+1e-6)
        if ca>-.35: cor.append(i)        # anything tighter than ~110 degrees is a drawn point
    if len(cor)<2: return v
    for i in cor:                         # very narrow points: pull the tip in so the mitred outline can finish sharp
        if not cl and i in(0,n-1): continue
        a_,b_=v[i-1]-v[i],v[(i+1)%n]-v[i]; la,lb=np.linalg.norm(a_),np.linalg.norm(b_); a_=a_/la; b_=b_/lb; r_=1/max(np.sin(np.arccos(np.clip(a_@b_,-1,1))/2),.05)
        if r_>5: e=(a_+b_)/np.linalg.norm(a_+b_); v[i]=v[i]+e*min(9.5*(r_-5),.45*min(la,lb))
    out_=[]; seq=cor+([cor[0]+n] if cl else [])
    for a_,b_ in zip(seq[:-1],seq[1:]):
        r=v[[i%n for i in range(a_,b_+1)]]; r2=resamp(r,2); e0,e1=r2[0].copy(),r2[-1].copy(); r2=gs(r2,min(16,len(r2)/5)) if len(r)>2 else r2; r2[0],r2[-1]=e0,e1; out_.append(r2)
    return np.concatenate(out_)
def ink_contour(q):
    f=denoise(np.array([zone(*p) for p in q])); parts=[]
    for v_,r,cl in runs(q.astype(float),f):
        e_,s_=SPEC[int(v_)]
        if v_==2: parts.append(hairline(r,cl)); continue
        r=gs(r,3 if v_!=2 else 1.2,cl) if len(r)>12 else r; r2=resamp(rdp(r,e_,cl),2,cl); parts.append(gs(r2,s_,cl) if s_>=1 and len(r2)>8 else (rdp(r,e_,cl) if v_==2 else r2))
    return np.concatenate(parts)
Af=cv2.copyMakeBorder((g(A,1.5)>.5).astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT); cs,_=cv2.findContours(Af,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
OUT=[ink_contour(q_[:,0]-2) for q_ in cs if cv2.contourArea(q_)>900]
HP=[hairline(q_[:,0].astype(float),True) for q_ in cv2.findContours(hair.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(q_)>300]
_m=np.zeros((H,W),np.uint8); cv2.fillPoly(_m,[np.round(q*16).astype(np.int32) for q in HP],1,cv2.LINE_8,4); _m=(_m>0)&A&~eye; lost=hair&~_m; skin=(skin|lost)&~_m; sm|=cv2.dilate(sm.astype(np.uint8),np.ones((31,31),np.uint8))>0 if False else lost; hair=_m
img=np.tile(hexc(PAL['bg']),(H,W,1)); cov=np.zeros((H,W),np.float32)
def put(m,c,s=0.9):
    global img
    a=g(m,s)[...,None]; img=img*(1-a)+hexc(c)*a
A2=np.where(cv2.dilate((hair|(np.isin(bg_,list(fine))&((P[...,2]<.2)|(P[...,2]>.7)))).astype(np.uint8),np.ones((25,25)))>0,g(A,1.5),g(A,5)); O=(A2>0.5)|A; ol=cv2.dilate(O.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
put(cv2.dilate(A.astype(np.uint8),np.ones((9,9),np.uint8))>0,PAL['ink'],0.9); put(skin,PAL['skin']); put(hi,PAL['skinH']); put(sm,PAL['skinS'])
ns=fill(nl,shorts,8); put(shorts,PAL['short']); ss=clean(shorts&(fill(nl,shorts,30)<0.22),14,9000)&shorts; ss&=(np.abs(P@rt.astype(np.float32))>0.075); put(ss,PAL['shortS'])
put(hair,PAL['hair']); 
# one hair highlight: a broken band around the crown, cut by the locks
hs=[]
def blade(pts,wd,col):   # tapered hair stroke, clipped to the hair
    global img
    q=np.array(pts,float); t=np.linspace(0,1,120)[:,None]; q=(1-t)**2*q[0]+2*t*(1-t)*q[1]+t*t*q[2]; m=np.zeros((H,W),np.uint8)
    for i,(u,zz) in enumerate(q):
        f=t[i,0]; r=wd*np.sin(np.pi*min(1,f*0.93+0.07))**0.7/2; cv2.circle(m,(int((W/2+u*px)*16),int((H/2-(zz-0.895)*px)*16)),int(max(1,r)*16),255,-1,cv2.LINE_AA,4)
    w=(m.astype(np.float32)/255*g(hair,0.8))[...,None]; img=img*(1-w)+hexc(col)*w
HF={'front':(( -.004,1.748),[(-.036,1.664),(.034,1.664),(-.088,1.640),(.090,1.645),(-.132,1.660),(.134,1.664)]),'34':((.0,1.748),[(-.058,1.668),(.012,1.664),(.066,1.655),(.106,1.640),(.142,1.660)]),
 'side':((-.010,1.748),[(-.088,1.664),(-.036,1.655),(.028,1.655),(.080,1.650),(.128,1.655),(.152,1.678)]),'back':((.0,1.740),[(-.034,1.585),(.036,1.590),(-.082,1.605),(.082,1.610),(-.130,1.655),(.132,1.660)])}[v]
for e in HF[1]:
    c0=HF[0]; st=(c0[0]+(e[0]-c0[0])*.28,c0[1]-abs(e[0])*.05); blade([st,(c0[0]+(e[0]-c0[0])*.92,c0[1]-(c0[1]-e[1])*.38),e],7.5,PAL['hairL'])
# one clean highlight: a crescent on the light side
hx={'front':-.052,'34':-.040,'side':-.070,'back':-.050}[v]
blade([(hx-.050,1.700),(hx-.010,1.735),(hx+.056,1.722)],24,PAL['hairH'])
if v=='side':   # ear: clean skin shape with a shadowed bowl
    def sp(p): p=np.array(p); return (np.stack([W/2+p[:,0]*px,H/2-(p[:,1]-.895)*px],1)*16).astype(np.int32)
    EO=np.array([(-.013,1.600),(-.007,1.620),(.006,1.633),(.022,1.632),(.032,1.618),(.031,1.600),(.021,1.582),(.012,1.566),(.001,1.558),(-.009,1.562),(-.012,1.576)]); EI=np.array([(-.003,1.604),(.004,1.618),(.016,1.621),(.022,1.612),(.018,1.599),(.009,1.590),(.004,1.578),(-.003,1.580),(-.001,1.592)])
    for q,cl in((EO,'skin'),(EI,'skinS')):
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[sp(np.array([[np.interp(t,range(len(q)+1),np.r_[q[:,i],q[0,i]]) for i in(0,1)] for t in np.linspace(0,len(q),90)]))],1,cv2.LINE_8,4); put(csmooth(m>0,10,50)&skin,PAL[cl])
put(eye,PAL['eye'],0.7)
# ================= line weights
T1=float(os.environ.get('T1','19')); T2=T1*.60; T3=T1*.35
S=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgba(1,1,1,1)
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def ink(q,w,a=0,b=1,lo=.42):
    """q: dense polyline px. a/b: 0 = anchored to another line (full weight), else fraction of length over which it lifts off to lo*w (rounded, never a needle)."""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    if d[-1]<6: return
    n=max(6,int(d[-1]/1.5)); u=np.linspace(0,d[-1],n); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1); t=u/d[-1]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    ang=np.abs(np.gradient(np.unwrap(np.arctan2(T[:,1],T[:,0])))); k=np.ones(41)/41; ang=np.convolve(np.pad(ang,20,mode='edge'),k,'valid')[:n]; pr=.93+.12*np.clip(ang/.03,0,1)     # press a touch harder through the turn
    ww=w*pr*(1 if not a else lo+(1-lo)*ss(t/a))*(1 if not b else lo+(1-lo)*ss((1-t)/b)); M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; L=np.r_[q+M,(q-M)[::-1]]
    c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.fill()
    for i in(0,-1): c.arc(*q[i],ww[i]/2,0,7); c.fill()
def ln(pts,w,a=.35,b=.35,soft=11,clip=None):   # control points in the view plane; straights with softened corners
    q=gs(resamp(np.array([P2(*p) for p in pts]),2),soft); q[0]=P2(*pts[0]); q[-1]=P2(*pts[-1]); ink(q,w,a,b)
def l3(pts,w,a=.35,b=.35,soft=11):             # same, from 3D points on the body
    ln([(np.dot(p,rt),p[2]) for p in pts],w,a,b,soft)
# overlaps (arm over ribs, chin over neck ...): traced as single strokes
def L_(n): return [I[n],I[n]+100]
dm=np.where(A,depth,-9).astype(np.float32); step=cv2.dilate(dm,np.ones((3,3),np.uint8))-dm; step=np.where(shorts,cv2.dilate(np.where(skin,dm,-9).astype(np.float32),np.ones((3,3),np.uint8))-dm,step)
occ=A&(step>(.018 if v=='side' else .012))&(step<5)&~hair&(P[...,2]>.03)
if v=='side': occ&=~((((P[...,2]>1.40)&(P[...,2]<1.53))|(P[...,2]<.66))&skin)
if v=='34': occ&=~(skin&(P[...,2]<.66)&(U>.06))
n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(occ.astype(np.uint8),np.ones((3,3),np.uint8))); occ&=np.isin(l,[i for i in range(1,n) if st[i,4]>900])
from skimage.morphology import skeletonize
def trace(sk,minlen):
    pts=set(map(tuple,np.argwhere(sk))); N8=[(a_,b_) for a_ in(-1,0,1) for b_ in(-1,0,1) if a_ or b_]; out_=[]
    while pts:
        def bfs(s0):
            pv={s0:None}; o_=[s0]
            for p in o_:
                for d_ in N8:
                    r=(p[0]+d_[0],p[1]+d_[1])
                    if r in pts and r not in pv: pv[r]=p; o_.append(r)
            return o_,pv
        o1,_p=bfs(next(iter(pts))); o2,pv=bfs(o1[-1]); path=[o2[-1]]
        while pv[path[-1]] is not None: path.append(pv[path[-1]])
        if len(path)>minlen: out_.append(np.array(path,float)[:,::-1])
        for p in path:
            for a_ in range(-6,7):
                for b_ in range(-6,7): pts.discard((p[0]+a_,p[1]+b_))
    return out_
dist=cv2.distanceTransform(A.astype(np.uint8),cv2.DIST_L2,5)
for q in trace(skeletonize(g(cv2.dilate(occ.astype(np.uint8),np.ones((15,15),np.uint8)),3)>.5),70):
    fz=nearF[int(q[len(q)//2][1]),int(q[len(q)//2][0])]; q=gs(q,4); q=gs(resamp(rdp(q,2 if fz else 5,False),2),3 if fz else 9)
    en=[0 if dist[min(int(e[1]),H-1),min(int(e[0]),W-1)]<26 or cv2.dilate(shorts[max(0,int(e[1])-20):int(e[1])+20,max(0,int(e[0])-20):int(e[0])+20].astype(np.uint8),np.ones((3,3))).any() else .22 for e in(q[0],q[-1])]
    ink(q,T2 if not fz else T2*.85,en[0],en[1])
def border(a,b,w,minlen,s,e0,e1,trim=0):
    ka=np.isin(win,a); kb=cv2.dilate(np.isin(win,b).astype(np.uint8),np.ones((7,7),np.uint8))>0; cs,_=cv2.findContours(ka.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    for q in cs:
        q=q[:,0]; f=kb[q[:,1],q[:,0]]
        if not f.any() or f.all(): continue
        r=np.where(~f)[0][0]; q=np.roll(q,-r,0); f=np.roll(f,-r); i=0
        while i<len(f):
            if f[i]:
                j=i
                while j<len(f) and (f[j] or f[j:j+14].any()): j+=1
                if j-i>minlen: ink(gs(resamp(rdp(gs(q[i:j].astype(float),2),2,False),2),s),w,e0,e1)
                i=j
            else: i+=1
def FF(k): return [I[k],I[k]+100]
for a_,b_ in(('f1','f2'),('f2','f3'),('f3','f4')): border(FF(a_),FF(b_),T3,30,3,.3,.3)
border(FF('toeB'),FF('toes')+FF('toeC'),T3,22,3,.4,.4); border(FF('toes'),FF('toeC'),T3,20,3,.4,.4)
exec(open('lines6.py').read())
S.flush(); a=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,S.get_stride())[:,:W].astype(np.float32)/255; a*=g(skin|eye,.8)
# garment and hair edges over skin: tier 2, cut with the same hand
S2=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S2); c.set_source_rgba(1,1,1,1); c.set_miter_limit(6)
def path(q): c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()
c.set_line_join(0); c.set_line_width(T2*.9)
for q in HP: path(q); c.stroke()
c.set_line_join(1); c.set_line_width(T2)
for q_ in cv2.findContours(shorts.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
    if cv2.contourArea(q_)>300: path(gs(resamp(rdp(gs(q_[:,0].astype(float),3,True),4,True),2,True),5,True)); c.stroke()
c.set_line_width(T3)
for q_ in cv2.findContours(eye.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]: path(gs(q_[:,0].astype(float),3,True)); c.stroke()
S2.flush(); a2=np.frombuffer(bytes(S2.get_data()),np.uint8).reshape(H,S2.get_stride())[:,:W].astype(np.float32)/255
# tier 1: the whole outer boundary, one weight, mitred so hair stays sharp
S3=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S3); c.set_source_rgba(1,1,1,1); c.set_fill_rule(1)
for q in OUT: path(q)
c.fill(); S3.flush(); inside=np.frombuffer(bytes(S3.get_data()),np.uint8).reshape(H,S3.get_stride())[:,:W].astype(np.float32)/255
S4=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S4); c.set_source_rgba(1,1,1,1); c.set_line_width(T1); c.set_line_join(0); c.set_miter_limit(13)
for q in OUT: path(q); c.stroke()
S4.flush(); rim=np.frombuffer(bytes(S4.get_data()),np.uint8).reshape(H,S4.get_stride())[:,:W].astype(np.float32)/255
def idline(m,ids,col,r):
    global img
    q=np.where(m,ids,-1).astype(np.float32); e=(cv2.dilate(q,np.ones((3,3)))!=cv2.erode(q,np.ones((3,3))))&(cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0); e=g(cv2.dilate(e.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))),1.6)>0.45; w=g(e,0.8)[...,None]; img=img*(1-w)+hexc(col)*w
idline(shorts,id0,PAL['shortL'],4)
K=np.maximum(a,a2)[...,None]; img=img*(1-K)+hexc(PAL['ink'])*K
base_=np.tile(hexc(PAL['bg']),(H,W,1)); i_=inside[...,None]; img=img*i_+base_*(1-i_); r_=rim[...,None]; img=img*(1-r_)+hexc(PAL['ink'])*r_
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8)); cv2.imwrite(out.replace('.png','_cut.png'),np.dstack([np.clip(img,0,255),np.maximum(inside,rim)*255]).astype(np.uint8))
