# geometry passes -> inked frame. python3 ink8.py out_dir f1 f2 ...
import sys,cv2,numpy as np,cairocffi as cairo
from skimage.morphology import skeletonize; from paint8 import paint; from geo8 import poly_sdf,W3
import os
from cut9 import cutaway; CUT=bool(os.environ.get('CUT'))
OUT=sys.argv[1]; PL=float(os.environ.get('PL','11')); EPS=float(os.environ.get('EPS','4.6'))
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
    z=np.load('/tmp/p8_%03d.npz'%f); a,b,cs=z['pa'],z['pb'],z['cs']; H,W=cs.shape; K=H/1080; id0=np.round(a[...,0]).astype(int); id0[z['a']<.5]=0; dep=np.where(id0>0,a[...,2],-9.); OW=3.5*K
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
    hand=hd&skin; nr=cv2.dilate(skin.astype(np.uint8),np.ones((int(13*K)|1,)*2,np.uint8))>0; nl=ext(np.where(skin,b[...,0],0),skin,2.0*K)
    # the lighting is spread along the surface only: it never leaks from the arm onto the chest behind it
    h2,w2=H//2,W//2; ds=lambda x:cv2.resize(x.astype(np.float32),(w2,h2),interpolation=cv2.INTER_NEAREST); d2=ds(dep); s2=ds(skin)>.5
    cx=(s2[:,1:]&s2[:,:-1]&(np.abs(d2[:,1:]-d2[:,:-1])<.012)).astype(np.float32); cy=(s2[1:]&s2[:-1]&(np.abs(d2[1:]-d2[:-1])<.012)).astype(np.float32)
    def flow(f,sig):
        f=ds(np.where(skin,f,0)); 
        for _ in range(int((sig*K/2)**2*2)):
            dx=(f[:,1:]-f[:,:-1])*cx*.24; dy=(f[1:]-f[:-1])*cy*.24; f[:,:-1]+=dx; f[:,1:]-=dx; f[:-1]+=dy; f[1:]-=dy
        return f
    up_=lambda f:cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR)
    FD=flow(.55*b[...,0]+.45*b[...,1],PL); cv=flow(b[...,2],PL*.72)
    pc=z['pc']; pr=z['pr']; chest=(np.abs(pc[...,0])<.17)&(pc[...,1]<.0)&(pc[...,2]>1.0)&(pc[...,2]<1.45)&(a[...,1]<.5); chest=ds(chest)>.5
    TOT=FD+np.clip(cv,-.006,.004)*42; csh=flow(((cs<.02)&(b[...,0]>.05)).astype(np.float32),4.0)
    hz=ds(pc[...,2])>1.47                       # head and neck
    # parts drawn on their own, back to front, so every plane ends exactly on the contour line
    armf=ds(a[...,1])>.5; xr=ds(pr[...,0]); hand2=ds(hand)>.5; far=s2&armf&(xr<0); nea=s2&armf&(xr>0); HD=skin&(a[...,1]<.5)&(np.abs(pr[...,0])<.115)&(pr[...,2]>np.interp(pr[...,1],[-.12,-.09,-.045,0,.03,.06,.1],[1.592,1.596,1.606,1.628,1.648,1.69,1.72])); hdd=ds(HD)>.5; hdd=absorb(hdd,s2,int(600*K*K)); q_=cv2.connectedComponentsWithStats(hdd.astype(np.uint8)); hdd=q_[1]==(1+int(np.argmax(q_[2][1:,4]))) if q_[0]>1 else hdd; body=s2&~armf&~hdd
    def grow(m,n):
        m=m.astype(np.float32); s_=s2.astype(np.float32)
        for _ in range(n): q=m.copy(); q[:,1:]=np.maximum(q[:,1:],m[:,:-1]*cx); q[:,:-1]=np.maximum(q[:,:-1],m[:,1:]*cx); q[1:]=np.maximum(q[1:],m[:-1]*cy); q[:-1]=np.maximum(q[:-1],m[1:]*cy); m=q
        return m>.5
    el_=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r)+1,)*2)
    def plane(m,P,rad,amin):                    # calm the shape, then cut it with long straights
        w=g(P,7*K/2); e=g(m&P,7*K/2)/np.maximum(w,1e-4); near=cv2.dilate(P.astype(np.uint8),el_(9*K/2))>0; q=np.where(P,m,(e>.5)&near); q=np.pad(q.astype(np.uint8),40)
        q=cv2.morphologyEx(cv2.morphologyEx(q,cv2.MORPH_OPEN,el_(rad*K/2)),cv2.MORPH_CLOSE,el_(rad*K/2))[40:-40,40:-40]>0; q=absorb(q,P,amin*K*K/4)
        return [gs(resamp(rdp(gs(resamp(u*2+.5,1.5,True),4.0*K,True),EPS*K,True),1.5,True),1.5*K,True) for u in iso(g(q,1.0),.5,amin*K*K/5)]
    plane2=lambda m,am:[gs(resamp(rdp(gs(resamp(u,1.5,True),2.5*K,True),3.4*K,True),1.5,True),.9*K,True) for u in iso(g(m,.8),.5,am*K*K)]
    ALL=[np.array([[0,0],[W,0],[W,H],[0,H]],float)]
    for P,cl in((body,None),(hdd,2),(far,None),(nea,1)):
        if cl==2:                               # shadow the jaw throws on the neck: the jaw outline itself, moved down
            H_=(cv2.resize(hdd.astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)); nk=skin&(a[...,1]<.5)&(np.abs(pc[...,0])<.14)&(pc[...,2]>1.36)&(pc[...,2]<1.62)&(H_<1)
            for (dx_,dy_),cc in(((10,27),'deep'),((3,9),'blk')):
                sw=np.zeros((H,W),bool)
                for t_ in np.linspace(0,1,16): sw|=cv2.warpAffine(H_,np.float32([[1,0,dx_*K*t_],[0,1,dy_*K*t_]]),(W,H))>0
                sw&=cv2.dilate((nk|(H_>0)).astype(np.uint8),el_(3*K))>0; sw|=(H_>0); Q_=plane2(sw,300); fill(Q_,cc); edge(Q_,1.6*K) if cc=='blk' else 0

        Pg=grow(P,int(26*K)); T_=TOT; ch=chest
        hf=(T_<np.where(ch,.60,.55))|(cv<np.where(ch,-.0011,-.0017)); sh_=(T_<.25)|(csh>.5)|(ch&(cv<-.0030)); dp_=(T_<-.33); hf|=sh_; hf&=Pg; sh_&=Pg; dp_&=Pg&sh_
        c.push_group(); fill(ALL,'skin'); fill(plane(hf,Pg,7,1500),'half'); fill(plane(sh_,Pg,7,1700),'sh'); fill(plane(dp_,Pg,9,3200),'deep'); c.pop_group_to_source(); pt=c.get_source(); c.save(); path(tidy(iso(g(up_(P.astype(np.float32)),1.0),.5,60),1.0,.8*K,.5) if P is not body else ALL); c.clip(); c.set_source(pt); c.paint(); c.restore()
    # hands keep finer planes
    hm=hand&(pc[...,2]<.5)&(cv2.dilate((id0==4).astype(np.uint8),el_(26*K))>0); c.push_group(); fill(ALL,'skin'); e1=g(np.where(hm,nl<.52,0),2.0*K)/np.maximum(g(hm,2.0*K),1e-3); e2=g(np.where(hm,nl<.22,0),1.4*K)/np.maximum(g(hm,1.4*K),1e-3)
    fill(tidy(iso(e1,.5,90*K),1.6*K,1.8*K,.8),'half'); fill(tidy(iso(e2,.5,140*K),1.8*K,2.0*K,.8),'sh'); c.pop_group_to_source(); pt=c.get_source(); c.save(); path(reg(hm,2.0,1.6,.8)); c.clip(); c.set_source(pt); c.paint(); c.restore()
    inn=cutaway(z,a,skin,K,H,W,c,fill,edge,path,TOT,cv,up_,OW,PAL,iso,tidy,g) if CUT else np.zeros((H,W),bool); innd=cv2.dilate(inn.astype(np.uint8),np.ones((9,9),np.uint8))>0
    B_,M_,L_,E_=[np.full((H,W),-.05) for _ in range(4)]; B_[skin],M_[skin],L_[skin],E_[skin]=paint(z['pc'][skin],z['pr'][skin],a[...,1][skin],[(q[:3],q[3:6],q[6:15].reshape(3,3),q[15]) for q in z['geo']]); B_[innd]=-.05; L_[innd]=-.05; bl,md,ln=[g(ext(x,skin,.6),.5) for x in(B_,M_,L_)]
    ys=np.where(hair)[0]; hy=ys.max() if len(ys) else 0; hx=np.where(hair)[1]; eyez=np.zeros((H,W),bool)
    if len(ys): eyez[:hy+int(60*K),max(0,hx.min()-int(20*K)):hx.max()+int(20*K)]=True
    fill(tidy(iso(md,0,40),1.2,1.2*K,.8),'sh'); fill(tidy(iso(bl,0,25),1.0,.9*K,.6),'blk')
    EY=tidy(iso(g(E_,.5),0,12),.8,.5*K,.3); fill(EY,'eye'); edge(EY,1.4*K); path(iso(ln,0,6)); c.set_source_rgb(*rgb(PAL['ink'])); c.fill()
    # depth steps: arm over chest, fingers, chin over neck
    st=cv2.dilate(dep.astype(np.float32),np.ones((3,3),np.uint8))-dep; hand_=(z['pc'][...,2]<.5)&skin; hdz=skin&(pc[...,2]>1.40)&(pc[...,2]<1.62)&(a[...,1]<.5)&(np.abs(pc[...,0])<.10); hm_=skin&(pc[...,2]>1.483)&(pc[...,2]<1.75)&(a[...,1]<.5); hn_=cv2.dilate(hm_.astype(np.uint8),np.ones((7,7),np.uint8))>0; occ=skin&(st>np.where(hand_,.006,np.where(hdz,.007,.016)))&~(hdz&~hn_)&(st<3)&~hair; near_other=cv2.dilate((~skin).astype(np.uint8),np.ones((5,5),np.uint8))>0; occ&=~near_other
    n,l,s_,_=cv2.connectedComponentsWithStats(cv2.dilate(occ.astype(np.uint8),np.ones((3,3),np.uint8))); occ&=np.isin(l,[i for i in range(1,n) if s_[i,4]>90*K])
    dist=cv2.distanceTransform(skin.astype(np.uint8),cv2.DIST_L2,5)
    for q in trace(skeletonize(g(cv2.dilate(occ.astype(np.uint8),np.ones((5,5),np.uint8)),1.2)>.5),int(14*K)):
        _p=pc[int(q[len(q)//2][1]),int(q[len(q)//2][0])]; wristy=a[int(q[len(q)//2][1]),int(q[len(q)//2][0]),1]>.5 and .5<_p[2]<1.05 and len(q)<300*K
        mid_=(int(q[len(q)//2][1]),int(q[len(q)//2][0])); wristy|=bool(hand_[mid_]) and not cv2.dilate((id0==4).astype(np.uint8),el_(22*K))[mid_]
        face_=bool(np.median(hdz[q[:,1].astype(int),q[:,0].astype(int)])); print(f,'line',len(q),mid_,np.round(_p,3),face_) if os.environ.get('DBG') else 0
        if (len(q)<(24*K if face_ else 150*K) or wristy or inn[np.clip(q[:,1].astype(int),0,H-1),np.clip(q[:,0].astype(int),0,W-1)].mean()>.4) and (wristy or not hand_[mid_]): continue
        q=gs(resamp(rdp(gs(q,2.5),(4.2 if face_ else 1.0)*K,False)),1.2 if face_ else 1.8); en=[0 if dist[int(np.clip(e[1],0,H-1)),int(np.clip(e[0],0,W-1))]<9*K else .3 for e in(q[0],q[-1])]; ink(q,OW*(1.0 if len(q)>60*K else .8),*en)
    c.restore(); edge(SK,OW*.8)
    # ---- iron, then hair
    for i,(base,dark,lite) in {3:('iron','ironS','ironL'),4:('steel','steelS','steel')}.items():
        m=id0==i
        if m.sum()<20: continue
        R=reg(m,.9,.7,0,.7,20); fill(R,base); c.save(); path(R); c.clip(); fill(reg(m&(fl<.18),.8,.8,0,.7,20),dark); fill(reg(m&(fl>.72),.8,.8,0,.7,20),lite)
        if i==3:                                   # facet edges
            e=m&(cv2.dilate(fl,np.ones((3,3)))-cv2.erode(fl,np.ones((3,3)))>.12)&(cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0)&(st<.01); a_=g(e,.7)*.0
        c.restore(); edge(R,OW*.72)
    fill(HR,'hair'); c.save(); path(HR); c.clip(); hp=np.full((H,W),-.05); hq=np.full((H,W),-.05); pp=z['pr'][hair]; hp[hair]=np.max([poly_sdf(pp[:,[0,2]],q) for q in HMID],0); hq[hair]=np.max([poly_sdf(pp[:,[0,2]],q) for q in HHI],0); fill(tidy(iso(g(ext(hp,hair,.6),.6),0,260*K),1.0,1.0*K,0),'hairM'); fill(tidy(iso(g(ext(hq,hair,.6),.6),0,20),1.0,1.0*K,0),'hairH'); c.restore()
    S.flush(); im=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3]; cv2.imwrite('%s/f%03d.png'%(OUT,f),im)
for f in map(int,sys.argv[2:]): frame(f)
