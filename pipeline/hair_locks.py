# his messy mod cut, laid lock by lock over the finished front and 3/4 pictures. Nothing outside the hair changes.  python3 hair_locks.py
import cv2,json,numpy as np,cairocffi as cairo
BG=(232,227,219); BASE='#0a0b0f'; T1='#151821'; T2='#282e3c'; rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
VIEW={
# outline clockwise. T = a point, N = the gap between two points, P = plain corner. Section letter says which way the strands curl
'front':dict(crown=(872,58),keep=[(960,1009,384,425),(709,735,396,425)],soft=[(938,410,34,52)],spot=[(943,445,7),(824,378,9),(753,344,5)],wipe=[(690,709,423,445)],air=lambda x,y:(x<697)|(x>1010),
 R='P806,46 P850,38 P900,44 N946,62 T972,68 N968,74 N990,88 T1032,124 N1019,124 T1096,222 N1053,195 T1073,226 N1058,217 T1094,312 N1055,264 T1070,350 N1046,316 T1055,408 N1030,360 T1024,432 N1008,388 P1000,381 P991,371',
 F='T979,396 N977,338 T957,444 N949,326 T913,359 N917,322 T872,388 N880,304 T825,396 N832,324 T799,349 N813,296 T766,351 N760,318 T738,410 N729,348 P700,379 P705,399 P708,412',
 L='T700,438 N681,388 T640,437 N658,352 T632,374 N653,304 T605,330 N643,240 T622,252 N643,208 T603,220 N680,140 T656,150 N712,97 T700,97 N742,72 T733,68 N796,47'),
'34':dict(crown=(900,56),keep=[(691,706,398,430)],spot=[(812,332,8),(728,384,8),(822,346,7),(831,392,6),(847,348,11),(849,366,10),(846,388,9)],wipe=[(994,1012,448,480)],eye=[(836,355.6),(842,356),(846,360),(846.5,367),(844.5,374),(840,381.5),(836,383)],air=lambda x,y:(x<684)|(x>1017)|((y>395)&(x>1014-(y-395)*.36)),
 R='P820,44 P860,38 P915,42 N958,60 T986,68 N980,73 N996,82 T1042,116 N1031,118 T1118,214 N1071,186 T1092,216 N1079,208 T1136,300 N1086,254 T1106,336 N1081,304 T1114,424 N1066,366 T1076,446 N1049,410 T1046,488 N1026,420 T1007,492 N1011,394 P1012,362',
 F='T1000,350 N981,318 T962,360 N951,326 T934,408 N921,366 T900,410 N886,364 T855,452 P844.5,386 P847.5,372 P847,356 N838,318 T810,354 N811,306 T729,398 N752,314 T702,357 N710,302 P690,346 P688,350 P688,376 P693,404',
 L='T682,436 N670,380 P676,326 T644,380 N652,336 T582,396 N630,314 T604,330 N638,272 T593,302 N645,212 T622,220 N659,181 T624,196 N694,126 T678,130 N734,82 T718,84 N772,60 T764,56 N812,45')}
def outline(d):                                                                 # points joined by gentle curls instead of rulers
    A=[(q[0],float(q[1:].split(',')[0]),float(q[1:].split(',')[1]),sec) for sec in 'RFL' for q in d[sec].split()]; out=[]
    for (k,x,y,a),(k2,x2,y2,a2) in zip(A,A[1:]+A[:1]):
        b={('R','T'):.10,('R','N'):-.09,('F','T'):-.05,('F','N'):.08,('L','T'):-.09,('L','N'):.10}.get((a2,k2),0) if (k in 'TN' and k2 in 'TN') else (.04 if k2=='P' and k=='P' and y<90 else 0); p,q=np.array([x,y]),np.array([x2,y2]); v=q-p; c=(p+q)/2+np.array([v[1],-v[0]])*b; t=np.linspace(0,1,9)[:-1,None]; out+=list((1-t)**2*p+2*t*(1-t)*c+t*t*q)
    return np.array(out),[(x,y) for k,x,y,_ in A if k=='T'],[(x,y) for k,x,y,_ in A if k=='N']
def strand(C,T,n=60):
    C,T=np.array(C,float),np.array(T,float); K=np.array([C[0]*.20+T[0]*.80,C[1]+.24*(T[1]-C[1])]); t=np.linspace(0,1,n)[:,None]; P=(1-t)**2*C+2*t*(1-t)*K+t*t*T; D=np.gradient(P,axis=0); return P,D/np.linalg.norm(D,axis=1)[:,None]
def shine(C,tips,H,W,seed):                                                     # broken-up patches of light, every one stretched along the way the hair falls
    P=[];D=[]
    for T in tips: p,q=strand(C,T); P.append(p[6::5]); D.append(q[6::5])
    P=np.concatenate(P); D=np.concatenate(D); h,w=H//4,W//4; yy,xx=np.mgrid[:h,:w]*4.; w2=1/(((xx[...,None]-P[:,0])**2+(yy[...,None]-P[:,1])**2)+120)**1.6; fx,fy=(w2*D[:,0]).sum(2),(w2*D[:,1]).sum(2); r=np.random.default_rng(seed); n=lambda s:cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),s)
    an=np.arctan2(fy,fx); an=cv2.resize(np.cos(an).astype(np.float32),(W,H)),cv2.resize(np.sin(an).astype(np.float32),(W,H)); wob=n(38); wob=wob/wob.std()*.13; ux,uy=an[0]*np.cos(wob)-an[1]*np.sin(wob),an[0]*np.sin(wob)+an[1]*np.cos(wob); m=np.hypot(ux,uy)+1e-6; ux/=m; uy/=m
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
    band=np.exp(-((r-150)/78.)**2)*1.25+.30*np.exp(-((r-262)/50.)**2); lit=np.clip(1.0-(xx-(C[0]-30))/330.,.35,1.)*np.clip(dd/9.,0,1); L=N*.62+band*lit*1.9
    P_=[strand(C,q)[0] for q in gaps]; cut=np.zeros((H,W),np.float32)                                    # dark partings run up from the gaps, so the hair reads as clumps
    for i,p in enumerate(P_): z=p[int((.66,.50,.74,.58)[i%4]*59):]; n_=len(z); d_=np.gradient(z,axis=0); d_=d_/np.linalg.norm(d_,axis=1)[:,None]; q_=np.stack([-d_[:,1],d_[:,0]],1)*(np.linspace(0,1,n_)*3.6)[:,None]; cut=np.maximum(cut,layer(H,W,[np.concatenate([z-q_,(z+q_)[::-1]])]))
    L=L-cut*3
    st=lambda q,e:np.clip((q-e)/.10+.5,0,1).astype(np.float32); put(st(L,1.12)*new,T1); put(st(L,2.12)*new,T2)
    out=src.copy(); out[:H]=np.clip(f+.5,0,255).astype(np.uint8); ch=np.abs(out.astype(int)-src).max(2)>2; far=ch[:H]&~(cv2.dilate((old|(new>0)).astype(np.uint8),k(17))>0); print(v,'changed below the hair:',int(ch[H:].sum()),'| changed away from the hair:',int(far.sum())); cv2.imwrite('mP_%s.png'%v,out); return src,out
if __name__=='__main__':
    R=[paint(v) for v in('front','34')]; cv2.imwrite('/tmp/w.png',cv2.resize(np.hstack([r[1][20:520,560:1180] for r in R]),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC)); 
