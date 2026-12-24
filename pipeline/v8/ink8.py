# geometry passes -> inked frame. python3 ink8.py out_dir f1 f2 ...
import sys,cv2,numpy as np,cairocffi as cairo
from skimage.morphology import skeletonize; from paint8 import paint; from geo8 import poly_sdf,W3
OUT=sys.argv[1]
_w=lambda q:[tuple(W3((x,0,z))[[0,2]]) for x,z in q]
HMID=[_w(q) for q in([(-.078,1.690),(-.052,1.722),(-.014,1.738),(-.020,1.712),(-.030,1.726),(-.038,1.694),(-.048,1.714),(-.058,1.678),(-.064,1.700)],[(.022,1.738),(.056,1.718),(.076,1.684),(.060,1.700),(.056,1.680),(.044,1.712),(.036,1.698)])]; HHI=[_w([(-.066,1.700),(-.046,1.722),(-.022,1.733),(-.028,1.722),(-.036,1.714),(-.042,1.716),(-.054,1.698)])]
rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
PAL=dict(skin='#dcb193',sh='#94665f',half='#bd8c78',deep='#75494a',lite='#eccdb3',blk='#141117',hair='#141419',hairM='#343a49',hairH='#6a7386',eye='#ffffff',ink='#150d0d',bg='#f1eee9',iron='#2c2f39',ironS='#1a1b22',ironL='#4a4f5e',steel='#aeb4c0',steelS='#737987',pad='#3d4250',padS='#262a34',padL='#565d6e',leg='#23262f',short='#1b1c23',shortD='#0e0e13',shortL='#3b3f4d')
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def rdp(q,e,c): return cv2.approxPolyDP(np.asarray(q,np.float32).reshape(-1,1,2),e,c)[:,0].astype(float)
def resamp(q,step=1.5,c=False):
    if c: q=np.r_[q,q[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(4,int(d[-1]/step)); u=np.linspace(0,d[-1],n,endpoint=not c); return np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)
def gs(q,s,c=False):
    n=len(q); k=int(min(3*s,n-1))
    if k<1: return q
    x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); pad=np.r_[q[-k:],q,q[:k]] if c else np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]; return np.stack([np.convolve(pad[:,i],w,'valid') for i in(0,1)],1)
def iso(f,lev,amin=60):                       # sub-pixel contour of a field, as closed polygons (image padded so shapes close at the frame edge)
    from skimage.measure import find_contours
    p=np.pad(f,3,mode='constant',constant_values=float(f.min())-1 if f.min()<lev else lev-1); o=[]
    for c in find_contours(p,lev):
        q=c[:,::-1]-3; a=.5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))
        if a>amin: o.append(q[:-1])
    return o
def tidy(Q,pre,eps,soft): return [gs(resamp(rdp(gs(resamp(q,1.5,True),pre,True),eps,True),1.5,True),soft,True) for q in Q if len(q)>8]
def ext(a,m,s): w=g(m,s); return g(a*m,s)/np.maximum(w,1e-5)
def absorb(q,m,amin):
    q=q.copy()
    for val in(True,False):
        n,l=cv2.connectedComponents((q==val).astype(np.uint8)); inn=np.bincount(l[m&(q==val)],minlength=n); q[np.isin(l,[i for i in range(1,n) if inn[i]<amin])]=not val
    return q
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
            for a in range(-4,5):
                for b in range(-4,5): pts.discard((p[0]+a,p[1]+b))
    return o
def tips(v,K):                                  # keep the lock ends needle-sharp after smoothing
    v=v.copy(); i=0; cx=np.sign(np.dot(v[:,0],np.roll(v[:,1],-1))-np.dot(v[:,1],np.roll(v[:,0],-1)))
    while i<len(v) and len(v)>6:                # two close corners at the end of a lock become one point
        n=len(v); a,b,p,q=v[i],v[(i+1)%n],v[i-1],v[(i+2)%n]; w=np.linalg.norm(b-a); d1=a-p; d2=b-q; l1,l2=np.linalg.norm(d1),np.linalg.norm(d2)
        if w<15*K and min(l1,l2)>w*.9 and i<n-1:
            d1/=l1; d2/=l2; e=b-a
            if d1@d2>.15 and (d1[0]*e[1]-d1[1]*e[0])*cx>0 and (e[0]*-d2[1]+e[1]*d2[0])*cx>0: v[i]=(a+b)/2+(d1+d2)/np.linalg.norm(d1+d2)*w*.8; v=np.delete(v,i+1,0); continue
        i+=1
    n=len(v); cx=np.sign(np.dot(v[:,0],np.roll(v[:,1],-1))-np.dot(v[:,1],np.roll(v[:,0],-1))); o=v.copy()
    for i in range(n):
        a,b=v[i-1]-v[i],v[(i+1)%n]-v[i]; la,lb=np.linalg.norm(a),np.linalg.norm(b); e=a/la+b/lb; s=(-a[0]*b[1]+a[1]*b[0])*cx
        if s>0 and (a@b)/(la*lb)>-.2 and min(la,lb)>3: o[i]=v[i]-e/np.linalg.norm(e)*5*K
    return o
def frame(f):
    z=np.load('/tmp/p8_%03d.npz'%f); a,b,cs=z['pa'],z['pb'],z['cs']; H,W=cs.shape; K=H/1080; id0=np.round(a[...,0]).astype(int); id0[z['a']<.5]=0; dep=np.where(id0>0,a[...,2],-9.); OW=4.0*K
    S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S); c.set_miter_limit(8); c.set_fill_rule(1); c.set_source_rgb(*rgb(PAL['bg'])); c.paint()
    def path(Q,o=(0,0)):
        for q in Q: c.move_to(*(q[0]+.5+o)); [c.line_to(*(p+.5+o)) for p in q[1:]]; c.close_path()
    def fill(Q,col): path(Q); c.set_source_rgb(*rgb(PAL[col])); c.fill()
    def edge(Q,w): path(Q); c.set_source_rgb(*rgb(PAL['ink'])); c.set_line_width(w); c.set_line_join(0); c.stroke()
    def reg(m,pre,eps,soft,s=.8,amin=60): return tidy(iso(g(m,s),.5,amin),pre,eps*K,soft)
    def ink(q,w,ea=.4,eb=.4,lo=.12):
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if d[-1]<8: return
        n=max(8,int(d[-1]/1.5)); u=np.linspace(0,d[-1],n); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)+.5; t=u/d[-1]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; h=lambda x:np.clip(x,0,1)**.8
        ww=w*np.ones(n)*(1 if not ea else lo+(1-lo)*h(t/ea))*(1 if not eb else lo+(1-lo)*h((1-t)/eb)); M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; L=np.r_[q+M,(q-M)[::-1]]; c.set_source_rgb(*rgb(PAL['ink'])); c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.set_fill_rule(0); c.fill(); c.set_fill_rule(1)
    # every material: clean region, back to front, each region grown slightly under its neighbours so no gaps show
    skin=id0==1; hair=id0==2; near=cv2.dilate(skin.astype(np.uint8),np.ones((3,3),np.uint8))>0
    fing=np.zeros((H,W),bool); iron=np.isin(id0,(3,4)); hd=cv2.dilate(iron.astype(np.uint8),np.ones((int(41*K)|1,)*2,np.uint8))>0
    SK=reg(skin,2.0,1.1,1.2)
    everything=reg((id0>0)&~hair,1.6,1.0,1.0); HR=[tips(rdp(gs(resamp(q,1.,True),1.7,True),1.0*K,True),K) for q in iso(g(hair,.5),.5,25)]; path(HR); c.set_source_rgb(*rgb(PAL['ink'])); c.set_line_width(OW*1.7); c.set_miter_limit(5); c.stroke(); c.set_miter_limit(8); k=OW*.42; path(everything,(k,k*.8)); c.set_source_rgb(*rgb(PAL['ink'])); c.fill_preserve(); c.set_line_width(OW*1.1); c.set_line_join(0); c.stroke(); edge(everything,OW*1.25)
    fl=b[...,0]
    for i,(base,dark,lite) in {7:('short','shortD','short'),6:('leg','leg','leg'),5:('pad','padS','padL')}.items():
        m=id0==i
        if m.sum()<50: continue
        R=reg(m,1.2,1.2,0); fill(R,base); c.save(); path(R); c.clip(); fill(reg(m&(fl<.05),.8,1.2,0),dark); fill(reg(m&(fl>.55),.8,1.2,0),lite); sk_=cv2.morphologyEx(skin.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(45*K)|1,)*2)); sh=np.zeros((H,W),bool)
        for t_ in np.linspace(0,1,9): sh|=cv2.warpAffine(sk_,np.float32([[1,0,46*K*t_],[0,1,34*K*t_]]),(W,H))>0
        sh&=m&(fl>.05); fill(reg(sh,3,2.4,1.4,1.6,300*K),dark); c.restore(); edge(R,OW*.75)
    # ---- skin
    fill(SK,'skin'); c.save(); path(SK); c.clip()
    fld=ext(np.where(skin,b[...,0],0),skin,4.5*K); hand=hd&skin; litf=np.where(cs>.02,1.,0.); nl=ext(np.where(skin,b[...,0],0),skin,2.0*K)
    cv=ext(np.where(skin,b[...,2],0),skin,2.6*K); n1=ext(np.where(skin,b[...,1],0),skin,3.0*K); FD=.5*fld+.5*n1+np.clip(cv,-.006,.004)*42
    form=np.where(hand,nl<.22,FD<.24); cast=(cs<.02)&(b[...,0]>.05)&skin; cast=cv2.morphologyEx(cast.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(5*K)|1,)*2))>0
    nr=cv2.dilate(skin.astype(np.uint8),np.ones((int(13*K)|1,)*2,np.uint8))>0; M=(form&nr)|cast; M=np.where(hand,absorb(M,skin,120*K*K),absorb(M,skin,1500*K*K)); big=M&~cv2.dilate(hand.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    nf=skin&~hand; chest=skin&(np.abs(z['pc'][...,0])<.17)&(z['pc'][...,1]<.0)&(z['pc'][...,2]>1.0)&(z['pc'][...,2]<1.45)&(a[...,1]<.5); hf=((FD<np.where(chest,.60,.55))|(cv<np.where(chest,-.0011,-.0016))); gv=nf&nr&(cv<np.where(chest,-.0027,-.0036)); M=M|absorb(gv,nf&gv,700*K*K)&nr&~hand; hf=absorb(hf,nf,900*K*K); lt=(FD>.96)&nf&~cast; lt=absorb(lt,nf,1400*K*K); lt&=nf
    fill(tidy(iso(g(lt,2.2*K),.5,300*K),3.4*K,2.6*K,1.4),'lite'); fill(tidy(iso(g(hf,1.8*K),.5,200*K),3.0*K,2.4*K,1.4),'half')
    fill(tidy(iso(g(M,1.6*K),.5,150*K),3.2*K,2.6*K,1.6),'sh')
    dp=M&~hand&((FD<-.34)|(cv<-.0021)); dp=absorb(dp,nf&M,np.where(True,900*K*K,0).item()); fill(tidy(iso(g(dp,1.6*K),.5,160*K),3.0*K,2.2*K,1.4),'deep')
    gr=(cv<-.0050)&nf&~cv2.dilate(hair.astype(np.uint8),np.ones((int(61*K)|1,)*2,np.uint8)).astype(bool); fill(tidy([q for q in iso(g(gr,1.0*K),.5,620*K) if (lambda s:s[0]>2.6*s[1])(np.sort(cv2.minAreaRect(q.astype(np.float32))[1])[::-1])],2.0*K,1.6*K,1.0),'blk')
    B_,M_,L_,E_=[np.full((H,W),-.05) for _ in range(4)]; B_[skin],M_[skin],L_[skin],E_[skin]=paint(z['pc'][skin],z['pr'][skin],a[...,1][skin],[(q[:3],q[3:6],q[6:15].reshape(3,3),q[15]) for q in z['geo']]); bl,md,ln=[g(ext(x,skin,.6),.5) for x in(B_,M_,L_)]
    ys=np.where(hair)[0]; hy=ys.max() if len(ys) else 0; hx=np.where(hair)[1]; eyez=np.zeros((H,W),bool)
    if len(ys): eyez[:hy+int(60*K),max(0,hx.min()-int(20*K)):hx.max()+int(20*K)]=True
    fill(tidy(iso(md,0,40),1.2,1.2*K,.8),'sh'); fill(tidy(iso(bl,0,25),1.0,.9*K,.6),'blk')
    EY=tidy(iso(g(E_,.5),0,12),.8,.5*K,.3); fill(EY,'eye'); edge(EY,1.4*K); path(iso(ln,0,6)); c.set_source_rgb(*rgb(PAL['ink'])); c.fill()
    # depth steps: arm over chest, fingers, chin over neck
    st=cv2.dilate(dep.astype(np.float32),np.ones((3,3),np.uint8))-dep; hand_=(z['pc'][...,2]<.5)&skin; occ=skin&(st>np.where(hand_,.006,.016))&(st<3)&~hair; near_other=cv2.dilate((~skin).astype(np.uint8),np.ones((5,5),np.uint8))>0; occ&=~near_other
    n,l,s_,_=cv2.connectedComponentsWithStats(cv2.dilate(occ.astype(np.uint8),np.ones((3,3),np.uint8))); occ&=np.isin(l,[i for i in range(1,n) if s_[i,4]>90*K])
    dist=cv2.distanceTransform(skin.astype(np.uint8),cv2.DIST_L2,5)
    for q in trace(skeletonize(g(cv2.dilate(occ.astype(np.uint8),np.ones((5,5),np.uint8)),1.2)>.5),int(14*K)):
        if len(q)<260*K and np.linalg.norm(q[0]-q[-1])<.62*len(q)*1.0 and not hand_[int(q[len(q)//2][1]),int(q[len(q)//2][0])]: continue
        q=gs(resamp(rdp(gs(q,2.5),1.0*K,False)),1.8); en=[0 if dist[int(np.clip(e[1],0,H-1)),int(np.clip(e[0],0,W-1))]<9*K else .3 for e in(q[0],q[-1])]; ink(q,OW*(1.0 if len(q)>60*K else .8),*en)
    c.restore(); edge(SK,OW*.8)
    # ---- iron, then hair
    for i,(base,dark,lite) in {3:('iron','ironS','ironL'),4:('steel','steelS','steel')}.items():
        m=id0==i
        if m.sum()<20: continue
        R=reg(m,.9,.7,0,.7,20); fill(R,base); c.save(); path(R); c.clip(); fill(reg(m&(fl<.18),.8,.8,0,.7,20),dark); fill(reg(m&(fl>.72),.8,.8,0,.7,20),lite)
        if i==3:                                   # facet edges
            e=m&(cv2.dilate(fl,np.ones((3,3)))-cv2.erode(fl,np.ones((3,3)))>.12)&(cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0)&(st<.01); a_=g(e,.7)*.0
        c.restore(); edge(R,OW*.72)
    fill(HR,'hair'); c.save(); path(HR); c.clip(); hp=np.full((H,W),-.05); hq=np.full((H,W),-.05); pp=z['pr'][hair]; hp[hair]=np.max([poly_sdf(pp[:,[0,2]],q) for q in HMID],0); hq[hair]=np.max([poly_sdf(pp[:,[0,2]],q) for q in HHI],0); fill(tidy(iso(g(ext(hp,hair,.6),.6),0,30),1.0,1.0*K,0),'hairM'); fill(tidy(iso(g(ext(hq,hair,.6),.6),0,20),1.0,1.0*K,0),'hairH'); c.restore()
    S.flush(); im=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3]; cv2.imwrite('%s/f%03d.png'%(OUT,f),im)
for f in map(int,sys.argv[2:]): frame(f)
