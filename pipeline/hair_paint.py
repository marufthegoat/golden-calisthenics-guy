# hand-drawn hair laid over the finished front and 3/4 pictures. Nothing outside the hair changes.  python3 hair_paint.py
import cv2,json,numpy as np,cairocffi as cairo
BG=(232,227,219); BASE='#0a0b0f'; T1='#171b25'; T2='#2c3444'; rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
VIEW={
'front':dict(keep=[(960,1009,384,425),(706,735,396,425)],spot=[(943,445,7),(824,378,9),(753,344,5)],wipe=[],soft=[(938,410,34,52)],crown=[(935,5),(850,30)],mid=915,air=lambda x,y:(x<697)|(x>1010),
 # clockwise from the top. outline first (his own messy one), then the fringe from his left ear to his right
 pts=[(750,56),(820,40),(860,40),(902,49),(978,83),(1017,130),(1040,150),(1054,159),(1048,164),(1076,177),(1045,178),(1127,248),(1073,242),(1085,271),(1045,236),(1065,277),(1023,239),(1032,271),(1048,290),(1063,320),(1040,310),(1050,342),(1027,330),(1041,368),(1022,352),(1027,396),(1011,389),
  (1000,381),(991,371),(979,388),(978,342),(966,385),(954,447),(951,372),(943,330),(914,358),(917,331),(898,355),(871,386),(881,312),(861,343),(825,391),(828,328),(798,349),(816,292),(796,324),(767,351),(758,318),(749,358),(740,405),(731,344),(715,362),
  (700,379),(705,399),(708,412),(706,433),(671,384),(640,434),(658,300),(666,253),(679,222),(599,259),(622,237),(604,241),(631,211),(616,207),(634,198),(605,199),(649,172),(669,152),(634,158),(710,105),(706,87),(728,80),(768,65)],
 notch=[(1045,178),(1073,242),(1045,236),(1023,239),(1040,310),(978,342),(943,330),(917,331),(881,312),(828,328),(816,292),(758,318),(731,344),(671,384),(679,222),(631,211),(669,152)],
 # light: (where the strand ends, from, to, width, brightness)
 # (where the strand ends, from, to, width, brightness, lean)
 shine=[((632,240),.50,.80,13,2,3),((640,165),.55,.82,8,1,-3),((668,250),.42,.66,17,2,-5),((655,330),.50,.80,14,2,4),((690,345),.40,.62,12,1,-6),((705,350),.56,.84,17,2,-4),((742,340),.34,.60,19,2,5),((765,335),.60,.86,12,1,-5),((782,300),.42,.66,11,2,-7),((812,330),.30,.52,17,2,6),((830,340),.56,.86,15,2,-4),((862,345),.40,.62,12,1,5),((900,340),.50,.82,13,1,-5),((950,350),.44,.66,14,2,-5),((985,340),.58,.84,11,1,5),((1035,280),.46,.72,12,1,-4),((1090,236),.52,.82,11,1,3)]),
'34':dict(keep=[(691,706,398,430)],spot=[(812,332,8),(728,384,8),(822,346,7),(831,392,6),(847,348,11),(849,366,10),(846,388,9)],eye=[(836,355.6),(842,356),(846,360),(846.5,367),(844.5,374),(840,381.5),(836,383)],wipe=[(989,1012,448,480)],crown=[(965,0),(860,25)],mid=880,air=lambda x,y:(x<684)|(x>1017)|((y>395)&(x>1014-(y-395)*.36)),
 pts=[(744,72),(780,62),(791,49),(826,40),(852,40),(905,44),(925,49),(999,88),(1112,164),(1070,151),(1097,181),(1162,240),(1090,210),(1101,231),(1076,218),(1118,271),(1082,246),(1103,274),(1076,262),(1097,315),(1072,297),(1090,349),(1068,328),(1099,399),(1059,362),(1070,428),(1043,392),(1046,460),(1027,420),(1006,486),(1011,420),(1011,394),
  (1012,362),(1007,332),(1000,345),(981,320),(957,319),(950,330),(945,358),(937,398),(921,372),(904,400),(886,370),(869,384),(853,448),(848,410),(844.5,386),(847.5,372),(847,356),(842,342),(838,318),(813,355),(815,318),(808,308),(780,341),(728,394),(741,342),(752,311),(727,338),(702,357),(710,300),(683,342),
  (688,350),(688,376),(693,404),(682,433),(668,392),(672,352),(679,338),(676,325),(636,373),(646,338),(578,393),(617,336),(610,323),(585,341),(639,268),(605,293),(627,250),(645,223),(616,238),(674,176),(652,178),(682,156),(667,153),(701,133),(699,111),(726,103),(716,87),(762,76)],
 notch=[(1070,151),(1090,210),(1076,218),(1082,246),(1076,262),(1072,297),(1068,328),(1059,362),(1043,392),(1027,420),(921,372),(886,370),(838,318),(808,308),(752,311),(710,300),(676,325),(646,338),(639,268),(645,223),(674,176)],
 shine=[((598,345),.56,.86,14,2,3),((622,235),.52,.80,9,1,-3),((640,290),.44,.68,17,2,-5),((655,345),.60,.88,11,2,4),((672,240),.36,.56,15,2,5),((705,335),.46,.72,19,2,-4),((745,330),.34,.58,17,2,6),((755,335),.64,.88,11,1,-5),((790,320),.48,.76,16,2,-6),((822,320),.30,.50,14,1,5),((850,370),.52,.84,15,2,-4),((905,370),.34,.58,14,2,5),((925,375),.56,.84,13,1,-5),((980,320),.44,.68,14,1,5),((1040,400),.54,.80,13,1,-4),((1075,320),.44,.68,12,1,4),((1125,220),.50,.80,10,1,-3)])}
def strand(C,T,n=60):                                                            # how a hair runs: out over the dome, then down to its tip
    C,T=np.array(C,float),np.array(T,float); K=np.array([C[0]*.22+T[0]*.78,C[1]+.22*(T[1]-C[1])]); t=np.linspace(0,1,n)[:,None]; P=(1-t)**2*C+2*t*(1-t)*K+t*t*T; D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; return P,np.stack([-D[:,1],D[:,0]],1)
def blade(C,T,t0,t1,w,prof=((0,.34,.70,1),(0,1,.62,0)),off=0.,lean=0.):           # straight-edged shard: four corners a side, needle at both ends
    C=C[0] if T[0]<C[2] else C[1]; P,N=strand(C,T); i=np.unique(np.concatenate([np.linspace(t0*59,t1*59,7),np.interp(prof[0],[0,1],[t0*59,t1*59])]).round().astype(int)); s=(i-i[0])/max(i[-1]-i[0],1); q=np.interp(s,*prof)*w/2; m=P[i]+N[i]*off; o=np.concatenate([m-N[i]*q[:,None],(m+N[i]*q[:,None])[::-1]]); a=np.radians(lean); c=m[len(m)//2]; return (o-c)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+c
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
    hole|=cv2.dilate(eye,k(3))>0; hole=hole.astype(np.uint8); new=layer(H,W,[d['pts']]); need=hole&(new<.99); bgd=(ids==0)|ah&(cv2.dilate((np.isin(ids,hid)|(ids==0)).astype(np.uint8),k(1))>0)
    un=cv2.inpaint(un,hole,5,cv2.INPAINT_TELEA) if need.any() else un
    for x0,x1,y0,y1 in d['wipe']: un[y0:y1,x0:x1]=BG
    un[cv2.dilate(eye,k(2))>0]=alt[cv2.dilate(eye,k(2))>0]; wh=(un.astype(int).sum(2)>684)&((xx<684)|(xx>985))&(yy<490); un[wh]=BG
    crumbs=(cv2.dilate(o,k(26))>0)&air&(un.min(2)>150); un[crumbs]=BG
    halo=(cv2.dilate(o,k(16))>0)&(un.min(2)>150)&(un[...,0].astype(int)>un[...,2]-14)&(cv2.dilate(eye,k(9))==0); un[halo]=BG                                                     # pale crumbs round the old tips
    f=un.astype(np.float32)
    for x,y,a,b in d.get('soft',[]): w=np.clip(1.6-1.6*np.sqrt(((xx-x)/a)**2+((yy-y)/b)**2),0,1)[...,None]*(~(ah|adk))[...,None]; f=f*(1-w)+alt*w
    C=(*d['crown'],d['mid']); col=lambda h:np.array(rgb(h)[::-1])*255
    def put(a,h): f[:]=f*(1-a[...,None])+col(h)*a[...,None]
    if 'eye' in d:                                                                  # the corner his hair used to hide
        c_=cairo.ImageSurface(cairo.FORMAT_A8,W,H); q=cairo.Context(c_); q.move_to(*d['eye'][0]); [q.line_to(*p) for p in d['eye'][1:]]; q.set_line_width(1.5); q.stroke(); c_.flush(); lid=np.frombuffer(bytes(c_.get_data()),np.uint8).reshape(H,c_.get_stride())[:,:W].astype(np.float32)/255; put(layer(H,W,[d['eye']]),'#ffffff'); put(lid,'#1a0f0c')
    put(new,BASE); a1=[]; a2=[]
    for T,t0,t1,w,b,le in d['shine']:
        a1.append(blade(C,T,t0-.06,min(t1+.08,.97),w*1.9,lean=le)); 
        if b==2: a2+=[blade(C,T,t0,t1,w*.9,lean=le),blade(C,T,t0+.10,t1+.09,w*.36,off=w*.80,lean=le)]                         # bright core with a thin partner
    ln=[.80,.70,.84,.74]; put(layer(H,W,a1)*new,T1); put(layer(H,W,a2)*new,T2)
    put(layer(H,W,[blade(C,q,ln[i%4]-.05,.995,6,((0,.8,1),(0,1,.7))) for i,q in enumerate(d['notch'])])*new,BASE); put(layer(H,W,[blade(C,q,ln[i%4],.965,2.8,((0,.8,1),(0,1,0)),off=2.4) for i,q in enumerate(d['notch'])])*new,T2)
    out=src.copy(); out[:H]=np.clip(f+.5,0,255).astype(np.uint8); ch=np.abs(out.astype(int)-src).max(2)>2; far=ch[:H]&~(cv2.dilate((old|(new>0)).astype(np.uint8),k(17))>0); print(v,'changed below the hair:',int(ch[H:].sum()),'| changed away from the hair:',int(far.sum())); cv2.imwrite('mP_%s.png'%v,out); return src,out
if __name__=='__main__':
    R=[paint(v) for v in('front','34')]; cv2.imwrite('/tmp/w.png',np.hstack([r[1][20:520,560:1180] for r in R])); cv2.imwrite('/tmp/v.png',np.hstack([cv2.resize(r[1][280:500,670:1070],None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC) for r in R]))
