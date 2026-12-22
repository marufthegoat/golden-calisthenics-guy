# Designed forearm anatomy: window from the skin mask, muscles laid out in (t along the arm, w across it)
RPAL=dict(r='#cf2f2c',rs='#96191d',rh='#f08a78',f='#a81f22',t='#f0ebe0',ts='#c3bdb4',ln='#3a080b')
def quadpoly(top,bot,x0,x1,A_,B_,n=160):
    ts=np.linspace(0,1,n); X=lambda t:x0+(x1-x0)*t
    def pt(t,w): x=X(t); i=np.clip(np.round(x).astype(int)-x0,0,len(top)-1); return np.stack([x,top[i]*(1-w)+bot[i]*w],1)
    return pt
def curve(c,t): c=np.array(c,float); from_=np.interp(t,c[:,0],c[:,1]); return from_
def sm1(a,s): k=int(3*s); x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); return np.convolve(np.r_[np.full(k,a[0]),a,np.full(k,a[-1])],w,'valid')
for sg,(t0,t1,ins) in {1:(.0,.94,20),-1:(-.05,.95,10)}.items():
    e_=np.array([sg*.205,-.352,1.070],np.float32); w_=np.array([sg*.252,-.548,1.094],np.float32); ax=w_-e_; tt=((P-e_)@ax)/(ax@ax); off=0 if sg>0 else 100
    fr=skin&np.isin(win,[I[x]+off for x in('fore','hand','bi','tri')])&((P[...,0]>0)==(sg>0)); dis=cv2.distanceTransform(skin.astype(np.uint8),cv2.DIST_L2,5)
    m=fr&(tt>t0)&(tt<t1)&(dis>ins); n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); m=l==1+st[1:,4].argmax(); 
    if sg<0:
        cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); h_=np.zeros((H,W),np.uint8); q=max(cs,key=cv2.contourArea)[:,0]; cv2.fillPoly(h_,[cv2.convexHull(q)],1); fr=skin&(P[...,0]<0)&(P[...,1]<-.33); m=(h_>0)&fr&(dis>ins)
    m=csmooth(m,46 if sg>0 else 22,300)&fr
    xs=np.where(m.any(0))[0]; x0,x1=xs[0],xs[-1]; top=np.array([np.where(m[:,x])[0][0] if m[:,x].any() else np.nan for x in range(x0,x1+1)],float); bot=np.array([np.where(m[:,x])[0][-1] if m[:,x].any() else np.nan for x in range(x0,x1+1)],float); S_=22 if sg>0 else 10; top,bot=sm1(top,S_),sm1(bot,S_); pt=quadpoly(top,bot,x0,x1,0,0); sc_=(1.0 if sg>0 else .55)
    LX=np.zeros((H,W,3),np.float32)+hexc(RPAL['r']); 
    def poly(q,c,s=.8):
        k=np.zeros((H,W),np.uint8); cv2.fillPoly(k,[(q*16).astype(np.int32)],1,cv2.LINE_8,4); w=g(k,s)[...,None]; LX[:]=LX*(1-w)+hexc(c)*w
    def line(q,wd,c,ta=.25,tb=.25):
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; L=d[-1]; n=max(8,int(L/1.5)); u=np.linspace(0,L,n); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1); t=u/L; ww=wd*sc_*np.minimum(1,np.minimum(.15+.85*t/max(ta,1e-3),.15+.85*(1-t)/max(tb,1e-3))); T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; N_=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; poly(np.r_[q+N_,(q-N_)[::-1]],c,.7)
    T=np.linspace(0,1,160); sp=lambda c:sm1(curve(c,T),9)
    B=[sp([(0,-.1),(1,-.1)]),sp([(0,.30),(.30,.30),(.62,.36),(.85,.24),(1,-.05)]),sp([(0,.54),(.32,.54),(.65,.62),(1,.50)]),sp([(0,.77),(.35,.78),(.7,.86),(1,.90)]),sp([(0,1.1),(1,1.1)])]
    tip=[.50,.38,.56,.42]
    for i in range(4):   # bellies: shadow on the lower side, a highlight on the upper, fibres along the flow
        a_,b_=B[i],B[i+1]; k=T>.30; u=T[k]; env=np.sin(np.clip((u-.30)/.66,0,1)*np.pi)**.6; lo=b_[k]; poly(np.r_[pt(u,lo),pt(u,lo-(b_-a_)[k]*.34*env)[::-1]],RPAL['rs'])
        for f_,t_a,t_b in ((.30,.52,.80),(.46,.44,.92),(.60,.56,.86)):
            q=(T>t_a)&(T<t_b); line(pt(T[q],(a_+(b_-a_)*f_)[q]),5.0,RPAL['f'],.4,.4)
        q=(T>.50)&(T<.74); line(pt(T[q],(a_+(b_-a_)*(.36 if i else .52))[q]),9,RPAL['rh'],.5,.5)
    for i in range(4):   # tendons taper to a point inside each belly
        a_,b_=B[i],B[i+1]; mid=(np.maximum(a_,0)+np.minimum(b_,1))/2; hf=(np.minimum(b_,1.02)-np.maximum(a_,-.02))/2; k=T<=tip[i]; u=T[k]; sh=np.clip(1-np.clip((u-.16)/(tip[i]-.16),0,1)**1.3,0,1); poly(np.r_[pt(u,(mid[k]-hf[k]*sh)),pt(u,(mid[k]+hf[k]*sh))[::-1]],RPAL['t']); poly(np.r_[pt(u,mid[k]+hf[k]*sh*.30),pt(u,mid[k]+hf[k]*sh)[::-1]],RPAL['ts'])
    for i in (1,2,3): line(pt(T,B[i]),8.5,RPAL['ln'],.05,.12)
    w=g(m,.8)[...,None]; img=img*(1-w)+LX*w
    k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11) if sg>0 else (7,7)); mu=m.astype(np.uint8); ink_=(cv2.dilate(mu,k1)>0)&~m; lip=(cv2.dilate(mu,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27) if sg>0 else (15,15)))>0)&~(cv2.dilate(mu,k1)>0)&fr
    put(lip,PAL['skinH'],.8); put(ink_&skin,PAL['ink'],.8); a*=1-g(m|ink_,.8)
