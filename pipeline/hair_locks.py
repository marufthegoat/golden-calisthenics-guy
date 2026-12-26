# his messy mod cut, laid lock by lock over the finished front and 3/4 pictures. Nothing outside the hair changes.  python3 hair_locks.py
import cv2,json,numpy as np,cairocffi as cairo
BG=(232,227,219); BASE='#0a0b0f'; T1='#151821'; T2='#282e3c'; rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
VIEW={
# outline clockwise. T = a point, N = the gap between two points, P = plain corner. Section letter says which way the strands curl
'front':dict(crown=(908,60),cross=[((905,58),(772,112),26,-.20),((920,60),(1012,150),28,.20),((880,74),(826,168),18,-.16),((812,96),(752,338),44,-.10),((890,150),(838,322),30,.14),((930,120),(1000,330),40,.13),((760,170),(664,330),36,-.16),((985,150),(1052,300),30,.12),((846,190),(880,310),20,-.12)],keep=[(960,1009,384,425),(709,735,396,425)],soft=[(938,410,34,52)],spot=[(943,445,7),(824,378,9),(753,344,5),(797,345,9),(979,383,7)],wipe=[(690,709,423,445)],air=lambda x,y:(x<697)|(x>1010),
 R='P872,19 P898,22 N936,36 T974,52 N960,54 T1024,88 N998,89 T1086,200 N1036,170 T1052,192 N1043,184 T1080,254 N1056,236 T1102,336 N1048,282 T1058,340 N1044,316 T1064,430 N1024,352 T1032,398 N1008,388 P1000,381 P991,371',
 F='T985,380 N977,352 T953,454 N949,316 T919,352 N925,331 T868,392 N887,294 T857,366 N861,338 T817,404 N837,308 T792,347 N819,284 T765,352 N767,334 T730,420 N727,350 P700,379 P705,399 P708,412',
 L='T692,446 N677,381 T662,400 N667,368 T620,434 N653,304 T637,322 N646,290 T593,320 N640,220 T607,234 N666,146 T648,154 N701,106 T664,113 N724,84 T714,82 N758,58 T734,57 N806,37 T784,36 N854,21 T838,15'),
'34':dict(crown=(938,58),cross=[((930,56),(790,108),28,-.20),((950,60),(1046,150),28,.20),((915,72),(872,176),18,-.14),((838,100),(760,330),46,-.12),((900,150),(850,370),40,-.08),((950,130),(1010,300),44,.14),((770,130),(664,300),38,-.16),((1010,170),(1090,360),38,.14),((880,210),(918,350),22,.12)],keep=[(691,706,398,430)],spot=[(812,332,8),(728,384,8),(822,346,7),(831,392,6),(847,348,11),(849,366,10),(846,388,9)],wipe=[(990,1012,455,480)],eye=[(836,355.6),(842,356),(846,360),(846.5,367),(844.5,374),(840,381.5),(836,383)],air=lambda x,y:(x<684)|(x>1017)|((y>395)&(x>1014-(y-395)*.36)),
 R='P912,18 P940,22 N972,38 T1012,56 N992,58 T1046,94 N1014,94 T1106,186 N1056,158 T1074,184 N1064,174 T1140,296 N1082,240 T1098,272 N1085,258 T1122,374 N1073,308 T1090,350 N1077,328 T1096,454 N1055,382 T1060,422 N1047,404 T1040,502 N1024,424 T1010,470 N1011,394 P1012,362',
 F='T1004,341 N988,322 T967,378 N959,316 T926,422 N931,350 T906,390 N899,352 T857,462 P844.5,386 P847.5,372 P847,356 N840,308 T801,363 N812,330 T784,352 N803,294 T726,404 N747,330 T706,350 N723,290 P690,346 P688,350 P688,376 P693,404',
 L='T684,442 N671,380 P676,326 T652,368 N656,338 T570,406 N632,302 T612,320 N637,282 T591,324 N643,214 T627,228 N652,196 T609,232 N688,130 T668,140 N712,102 T678,107 N738,80 T730,79 N784,53 T760,52 N838,32 T816,32 N892,20 T872,13')}
def outline(d):                                                                 # points joined by gentle curls instead of rulers
    A=[(q[0],float(q[1:].split(',')[0]),float(q[1:].split(',')[1]),sec) for sec in 'RFL' for q in d[sec].split()]; A=[(k,x,y if y>64 else 64-(64-y)*.76,z) for k,x,y,z in A]; out=[]
    for (k,x,y,a),(k2,x2,y2,a2) in zip(A,A[1:]+A[:1]):
        b={('R','T'):.10,('R','N'):-.09,('F','T'):-.05,('F','N'):.08,('L','T'):-.09,('L','N'):.10}.get((a2,k2),0) if (k in 'TN' and k2 in 'TN') else (.04 if k2=='P' and k=='P' and y<90 else 0); p,q=np.array([x,y]),np.array([x2,y2]); v=q-p; c=(p+q)/2+np.array([v[1],-v[0]])*b; t=np.linspace(0,1,9)[:-1,None]; out+=list((1-t)**2*p+2*t*(1-t)*c+t*t*q)
    return np.array(out),[(x,y) for k,x,y,_ in A if k=='T'],[(x,y) for k,x,y,_ in A if k=='N']
def strand(C,T,n=60):
    C,T=np.array(C,float),np.array(T,float); K=np.array([C[0]*.20+T[0]*.80,C[1]+.24*(T[1]-C[1])]); t=np.linspace(0,1,n)[:,None]; P=(1-t)**2*C+2*t*(1-t)*K+t*t*T; D=np.gradient(P,axis=0); return P,D/np.linalg.norm(D,axis=1)[:,None]
def curl(R,T,w,bend,off=0.,t0=0.,t1=1.,prof=((0,.12,.5,.8,1),(.5,.85,1,.6,0))):              # one lock that crosses over the rest
    R,T=np.array(R,float),np.array(T,float); v=T-R; K=R*.45+T*.55+np.array([v[1],-v[0]])*bend; t=np.linspace(t0,t1,24)[:,None]; P=(1-t)**2*R+2*t*(1-t)*K+t*t*T; D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; N=np.stack([D[:,1],-D[:,0]],1); full=np.interp(t[:,0],[0,.12,.5,.8,1],[.5,.85,1,.6,0])*w/2; q=(full if off==0 else np.interp((t[:,0]-t0)/(t1-t0),*prof)*2.0)[:,None]; P=P+N*(full*off)[:,None]; return np.concatenate([P-N*q,(P+N*q)[::-1]])
def shine(C,tips,H,W,seed):                                                     # broken-up patches of light, every one stretched along the way the hair falls
    P=[];D=[]
    for T in tips: p,q=strand(C,T); P.append(p[6::5]); D.append(q[6::5])
    P=np.concatenate(P); D=np.concatenate(D); h,w=H//4,W//4; yy,xx=np.mgrid[:h,:w]*4.; w2=1/(((xx[...,None]-P[:,0])**2+(yy[...,None]-P[:,1])**2)+120)**1.6; fx,fy=(w2*D[:,0]).sum(2),(w2*D[:,1]).sum(2); r=np.random.default_rng(seed); n=lambda s:cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),s)
    an=np.arctan2(fy,fx); an=cv2.resize(np.cos(an).astype(np.float32),(W,H)),cv2.resize(np.sin(an).astype(np.float32),(W,H)); wob=n(38); wob=wob/wob.std()*.24; ux,uy=an[0]*np.cos(wob)-an[1]*np.sin(wob),an[0]*np.sin(wob)+an[1]*np.cos(wob); m=np.hypot(ux,uy)+1e-6; ux/=m; uy/=m
    base=n(3.4); base/=base.std(); Y,X=np.mgrid[:H,:W].astype(np.float32); acc=base.copy(); 
    for sg in(1,-1):
        x,y=X.copy(),Y.copy()
        for k in range(26): vx=cv2.remap(ux,x,y,1); vy=cv2.remap(uy,x,y,1); x=x+sg*vx*1.6; y=y+sg*vy*1.6; acc+=cv2.remap(base,x,y,1,borderMode=cv2.BORDER_REFLECT)*(1-k/26)
    acc=cv2.GaussianBlur(acc,(0,0),1.); return acc/acc.std()
def layer(h,w,polys,Z=1.):
    s=cairo.ImageSurface(cairo.FORMAT_A8,w,h); c=cairo.Context(s)
    for p in polys: c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
    s.flush(); return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
def paint(v):
    d=VIEW[v]; src=cv2.imread('mM_%s.png'%v); H0,W=src.shape[:2]; H=560; im=src[:H].copy(); alt=cv2.imread('rig/hs_%s.png'%v)[:H]; ids=cv2.imread('rig/h_%s_id.png'%v,-1); ids=ids if ids.ndim==2 else ids[...,0]; ids=cv2.resize(ids,(W,H0),interpolation=cv2.INTER_NEAREST)[:H]; nm=json.load(open('rig/h_%s_ids.json'%v)); nm=nm if isinstance(nm,list) else list(nm); hid=[i+1 for i,q in enumerate(nm) if str(q).startswith('Hair')]
    k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); g=im.astype(int); dark=((g.max(2)<62)&(g[...,0]>=g[...,2]-3)).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(dark); o=np.isin(lb,[i for i in range(1,n) if st[i,4]>2500 or (st[i,4]<500 and 250<st[i,1]<475)]).astype(np.uint8); o[495:]=0; old=cv2.dilate(o,k(4))>0
    ah=cv2.dilate(np.isin(ids,hid).astype(np.uint8),k(9))>0; eye=(alt.min(2)>243).astype(np.uint8); eye[:345]=0; eye[405:]=0; eye[:,:684]=0; eye[:,955:]=0; ne,le,se,_=cv2.connectedComponentsWithStats(eye); eye=np.isin(le,[i for i in range(1,ne) if se[i,4]>150]).astype(np.uint8); en=cv2.dilate(eye,k(5))>0; yy,xx=np.mgrid[:H,:W]; air=d['air'](xx,yy); un=im.copy(); un[old]=alt[old]; adk=cv2.dilate((alt.max(2)<62).astype(np.uint8),k(7))>0; adk&=~en; ah&=~(cv2.dilate(eye,k(3))>0); hole=(old&(ah|adk)&~air); un[old&air]=BG
    for x0,x1,y0,y1 in d['keep']: q=(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1); un[q]=im[q]; hole&=~q
    for x,y,a in d['spot']: hole|=((xx-x)**2+(yy-y)**2<a*a)
    hole|=cv2.dilate(eye,k(3))>0; hole=hole.astype(np.uint8); pts,tips,gaps=outline(d); new=layer(H,W,[pts]); need=hole&(new<.99); bgd=(ids==0)|ah&(cv2.dilate((np.isin(ids,hid)|(ids==0)).astype(np.uint8),k(1))>0)
    un=cv2.inpaint(un,hole,5,cv2.INPAINT_TELEA) if need.any() else un
    for x0,x1,y0,y1 in d['wipe']: un[y0:y1,x0:x1]=BG
    un[cv2.dilate(eye,k(2))>0]=alt[cv2.dilate(eye,k(2))>0]; wh=(un.astype(int).sum(2)>684)&((xx<684)|(xx>985))&(yy<490); un[wh]=BG
    crumbs=(cv2.dilate(o,k(26))>0)&air&(un.min(2)>150); un[crumbs]=BG
    un[(air&(yy<372))|(yy<250)|((xx<664)&(yy<490))]=BG
    halo=(cv2.dilate(o,k(16))>0)&(un.min(2)>150)&(un[...,0].astype(int)>un[...,2]-14)&(cv2.dilate(eye,k(9))==0); un[halo]=BG                                                     # pale crumbs round the old tips
    f=un.astype(np.float32)
    for x,y,a,b in d.get('soft',[]): w=np.clip(1.6-1.6*np.sqrt(((xx-x)/a)**2+((yy-y)/b)**2),0,1)[...,None]*(~(ah|adk))[...,None]; f=f*(1-w)+alt*w
    col=lambda h:np.array(rgb(h)[::-1])*255
    def put(a,h): f[:]=f*(1-a[...,None])+col(h)*a[...,None]
    if 'eye' in d:                                                                  # the corner his hair used to hide
        c_=cairo.ImageSurface(cairo.FORMAT_A8,W,H); q=cairo.Context(c_); q.move_to(*d['eye'][0]); [q.line_to(*p) for p in d['eye'][1:]]; q.set_line_width(1.5); q.stroke(); c_.flush(); lid=np.frombuffer(bytes(c_.get_data()),np.uint8).reshape(H,c_.get_stride())[:,:W].astype(np.float32)/255; put(layer(H,W,[d['eye']]),'#ffffff'); put(lid,'#1a0f0c')
    put(new,BASE); C=d['crown']; N=shine(C,tips,H,W,7 if v=='front' else 11); dd=cv2.distanceTransform((new>.5).astype(np.uint8),cv2.DIST_L2,5); r=np.hypot((xx-C[0])/1.,(yy-C[1])/1.15)
    band=np.exp(-((r-150)/78.)**2)*1.25+.30*np.exp(-((r-262)/50.)**2); lit=np.clip(1.0-(xx-(C[0]-30))/330.,.35,1.)*np.clip(dd/9.,0,1); big=cv2.GaussianBlur(np.random.default_rng(3).standard_normal((H,W)).astype(np.float32),(0,0),30); big/=big.std(); L=N*.66+band*lit*np.clip(1.55+.75*big,.2,2.8)
    P_=[strand(C,q)[0] for q in gaps]; cut=np.zeros((H,W),np.float32)                                    # dark partings run up from the gaps, so the hair reads as clumps
    for i,p in enumerate(P_): z=p[int((.66,.50,.74,.58)[i%4]*59):]; n_=len(z); d_=np.gradient(z,axis=0); d_=d_/np.linalg.norm(d_,axis=1)[:,None]; q_=np.stack([-d_[:,1],d_[:,0]],1)*(np.linspace(0,1,n_)*3.6)[:,None]; cut=np.maximum(cut,layer(H,W,[np.concatenate([z-q_,(z+q_)[::-1]])]))
    L=L-cut*3
    st=lambda q,e:np.clip((q-e)/.10+.5,0,1).astype(np.float32); put(st(L,1.12)*new,T1); put(st(L,2.12)*new,T2)
    N2=shine(C,tips,H,W,23)
    for R_,T_,w_,b_ in d['cross']:
        m=layer(H,W,[curl(R_,T_,w_,b_)])*new; fade=np.clip((np.hypot(xx-R_[0],yy-R_[1])-w_*.6)/(w_*.14),0,1); m=m*fade; put(m,BASE); t_=np.clip(((xx-R_[0])*(T_[0]-R_[0])+(yy-R_[1])*(T_[1]-R_[1]))/((T_[0]-R_[0])**2+(T_[1]-R_[1])**2),0,1); l2=N2*.6+2.1*np.exp(-((t_-.42)/.2)**2)*np.clip(1.05-(xx-C[0])/420.,.5,1.05); inn=layer(H,W,[curl(R_,T_,w_*.78,b_)])*fade*new
        put(st(l2,1.25)*inn,T1); put(st(l2,2.15)*inn,T2); put(layer(H,W,[curl(R_,T_,w_,b_,.96 if T_[0]<C[0] else -.96,.30,.97,((0,.5,1),(0,.62,0)))])*fade*new,T2)
    out=src.copy(); out[:H]=np.clip(f+.5,0,255).astype(np.uint8); ch=np.abs(out.astype(int)-src).max(2)>2; far=ch[:H]&~(cv2.dilate((old|(new>0)).astype(np.uint8),k(17))>0); print(v,'changed below the hair:',int(ch[H:].sum()),'| changed away from the hair:',int(far.sum())); cv2.imwrite('mP_%s.png'%v,out); return src,out
if __name__=='__main__':
    R=[paint(v) for v in('front','34')]; cv2.imwrite('/tmp/w.png',cv2.resize(np.hstack([r[1][20:520,560:1180] for r in R]),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC)); 
