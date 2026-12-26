# The "mix" look for any view or pose of the gold model. python3 mixink.py base out.png [az_degrees]
# reads base.png (old painted shading), base_id.png + base_ids.json (muscle ids), base_n.png (surface direction)
import sys,os,json,math,cv2,numpy as np,cairocffi as cairo
from skimage.measure import find_contours
base,out=sys.argv[1],sys.argv[2]; AZ=math.radians(float(sys.argv[3]) if len(sys.argv)>3 else 0); SC=float(os.environ.get('SC','.62'))     # SC: drawing scale, 1 = the thumbnail
DOWN=float(os.environ.get('DOWN','1')); SC*=DOWN; rd=lambda f,fl=1:(lambda q:q if DOWN==1 else cv2.resize(q,None,fx=DOWN,fy=DOWN,interpolation=cv2.INTER_NEAREST if fl==2 else cv2.INTER_AREA))(cv2.imread(f,0 if fl==0 else 1))      # DOWN=.5: quick preview
src=rd(base+'.png'); H,W=src.shape[:2]; idm=rd(base+'_id.png',2).astype(int); ids=json.load(open(base+'_ids.json')); nr=rd(base+'_n.png').astype(np.float32)[...,::-1]/255*2-1
idx=np.round((idm[...,2]-4)/8).astype(int)+32*np.round((idm[...,1]-4)/8).astype(int)+1024*np.round((np.maximum(idm[...,0],4)-4)/8).astype(int); idx[idm.sum(2)<8]=0; idx[(idx<0)|(idx>len(ids))]=0
nm=['']+[str(n) for n in ids]; low=[n.lower() for n in nm]
PAL=dict(bg='#f4efe6',ink='#100a06',eye='#ffffff',hi='#fdee86',hair3='#3a4152'); TON=[(-9,'#7a4c07'),(.55,'#b37812'),(1.45,'#e6ad24'),(2.42,'#f8d65e'),(3.25,'#fdee86')]
rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5)); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3)); el=lambda r:cv2.getStructuringElement(2,(2*max(1,int(round(r)))+1,)*2); grow=lambda m,r:cv2.dilate(m.astype(np.uint8),el(r))>0
S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S); c.set_source_rgb(*rgb(PAL['bg'])); c.paint(); c.set_fill_rule(1)
def resamp(q,st,closed):
    if closed: q=np.r_[q,q[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(8,int(d[-1]/st)); u=np.linspace(0,d[-1],n,endpoint=not closed); return np.stack([np.interp(u,d,q[:,k]) for k in(0,1)],1)
def smooth(q,s,closed=True,st=2.):
    n=len(q); k=min(int(3*s/st),n//2-1)
    if k<1: return q
    x=np.arange(-k,k+1)*st; w=np.exp(-x*x/2/s/s); w/=w.sum(); p=np.r_[q[-k:],q,q[:k]] if closed else np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]; return np.stack([np.convolve(p[:,i],w,'valid') for i in(0,1)],1)
def cont(m,pre,sig,amin=400,eps=0):
    f=np.pad(g(m,pre),2); o=[]
    for q in find_contours(f,.5):
        q=q[:,::-1][:-1]-2
        if len(q)<9 or .5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))<amin: continue
        q=resamp(q,2.,True)
        if eps: q=resamp(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),eps,True)[:,0].astype(float),2.,True)
        o.append(smooth(q,sig) if sig else q)
    return o
def holes(m,a): n,l,st,_=cv2.connectedComponentsWithStats((~m).astype(np.uint8)); return m|np.isin(l,[i for i in range(1,n) if st[i,4]<a])
def path(Q):
    for q in Q: c.move_to(*(q[0]+.5)); [c.line_to(*(p+.5)) for p in q[1:]]; c.close_path()
def fill(Q,k): path(Q); c.set_source_rgb(*rgb(PAL.get(k,k))); c.fill()
def edge(Q,w,j=1): path(Q); c.set_source_rgb(*rgb(PAL['ink'])); c.set_line_width(w); c.set_line_join(j); c.stroke()
def clip(Q): c.save(); path(Q); c.clip()
keep=[]
def nearest(m,r):                                              # index of the closest pixel of m, for running colours under the new lines
    e=cv2.erode(m.astype(np.uint8),np.ones((r,r),np.uint8)); e=e if e.any() else m.astype(np.uint8); _,L=cv2.distanceTransformWithLabels(1-e,2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.where(e>0); lut=np.zeros(L.max()+1,np.int64); lut[L[iy,ix]]=np.arange(len(iy)); k=lut[L]; return iy[k],ix[k]
def paint(Q,m):
    iy,ix=nearest(m,3); b=np.dstack([src[iy,ix],np.full((H,W),255,np.uint8)]); buf=bytearray(b.tobytes()); keep.append(buf); clip(Q); c.set_source_surface(cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_RGB24,W,H,W*4)); c.paint(); c.restore()
def tips(v,wmax,ext):
    v=v.copy(); cx=np.sign(np.dot(v[:,0],np.roll(v[:,1],-1))-np.dot(v[:,1],np.roll(v[:,0],-1))); i=0
    while i<len(v)-1 and len(v)>8:
        n=len(v); a,b,p,q=v[i],v[i+1],v[i-1],v[(i+2)%n]; w=np.linalg.norm(b-a); d1,d2=a-p,b-q; l1,l2=np.linalg.norm(d1),np.linalg.norm(d2)
        if w<wmax and min(l1,l2)>w*.8:
            d1/=l1; d2/=l2; e=b-a
            if d1@d2>.3 and (d1[0]*e[1]-d1[1]*e[0])*cx>0 and (e[0]*-d2[1]+e[1]*d2[0])*cx>0: m=d1+d2; v[i]=(a+b)/2+m/np.linalg.norm(m)*(w*.7+ext); v=np.delete(v,i+1,0); continue
        i+=1
    return v
# ---- muscle groups: only the shapes an artist would draw
RULE=[('hair',['hair']),('eye',['eyel','eyer']),('shorts',['shorts','waistband']),('head',['headmerged','external ear']),('hfa',['handmergedf1']),('hfb',['handmergedf2']),('hfc',['handmergedf3']),('hfd',['handmergedf4']),('hft',['handmergedf5']),('hand',['handmerged']),('neck',['sternocleido','neckfill','scalen','platysma','hyoid','thyroid','longus colli','splenius','levator scap','semispinalis']),
 ('delt',['deltoid']),('obl',['abdominal part of','serratus']),('pec',['pectoralis','clavicle','sternum','manubrium']),('trap',['trapezius']),('back',['infraspinatus','teres','supraspinatus','scapula','rhomboid']),('lat',['latissimus','erector','thoracolumbar','longissimus','iliocostalis','spinalis']),
 ('ham',['biceps femoris','semitend','semimembran']),('bic',['biceps brachii','brachialis','coracobrach']),('tri',['triceps','anconeus']),('fore',['brachioradialis','extensor carpi radialis']),('forx',['extensor carpi','extensor digitorum of','extensor digiti','abductor pollicis longus','extensor pollicis','ulna','supinator']),('fflx',['flexor carpi','palmaris','flexor digitorum superf','flexor digitorum prof','pronator','radius','flexor pollicis']),
 ('abs',['rectus abdominis','linea alba','rectus sheath','pyramidalis','oblique front']),('obl',['oblique','transvers']),('glut',['gluteus','tensor','iliotib']),('rf',['rectus femoris','quadriceps','patell']),('vl',['vastus lat','vastus interm']),('vm',['vastus med']),('add',['adductor','gracilis','sartorius','pectineus','iliopsoas']),
 ('calf',['gastrocnemius','calcaneal tendon','plantaris']),('sol',['soleus','fibularis','fibula','peroneus']),('tib',['tibialis','tibia','extensor hallucis longus','extensor digitorum longus']),('toa',['big toe']),('tob',['second toe']),('toc',['third toe']),('tod',['fourth toe']),('toe',['little toe']),('foot',['foot','toe','calcane','talus','navicular','cuneiform','cuboid','metatars','hallucis','digitorum brevis','plantar','malleol'])]
names=['none']+[r[0]+s for r in RULE for s in('L','R')]; gid={n:i for i,n in enumerate(names)}; lutg=np.zeros(len(nm),int)
for i in range(1,len(nm)):
    n=low[i]; s='R' if ('right' in n or nm[i].endswith('R')) else 'L'
    TO=next((r for k,r in(('big toe','toa'),('second toe','tob'),('third toe','toc'),('fourth toe','tod'),('little toe','toe')) if k in n),None)
    if TO: r=TO
    elif any(k in n for k in('of left foot','of right foot')): r='foot'
    else: r=next((r for r,K in RULE if any(k in n for k in K)),None)
    if r in('hair','eye','shorts','head','neck') : s='L'
    lutg[i]=gid[r+s] if r else 0
G0=lutg[idx]; fg=idx>0; hair=G0==gid['hairL']; eye=G0==gid['eyeL']; shorts=G0==gid['shortsL']; skin=fg&~hair&~shorts
if shorts.any():                                                                            # belly never spills over the waistband, no scraps of finger inside the cloth
    cl_=cv2.morphologyEx(shorts.astype(np.uint8),cv2.MORPH_CLOSE,el(46*SC))>0; tor=np.isin(G0,[gid[k+q] for k in('abs','obl','glut','lat','back') for q in'LR']); mv=cl_&tor&skin
    n_,l_,st_,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8)); near_=cv2.dilate(shorts.astype(np.uint8),np.ones((7,7),np.uint8))>0
    for i in range(1,n_):
        if st_[i,4]<1500*SC*SC and (near_&(l_==i)).any(): mv|=l_==i
    if mv.any(): iy,ix=nearest(shorts,1); idx=np.where(mv,idx[iy,ix],idx); G0=np.where(mv,gid['shortsL'],G0); shorts=shorts|mv; skin=skin&~mv
unk=skin&((G0==0)|eye); 
if unk.any(): iy,ix=nearest(skin&~unk,1); G0=np.where(unk,G0[iy,ix],G0)
# the breastbone belongs half to each pec, so the chest line runs straight down the middle and both sides match
st_i=[i for i,n in enumerate(low) if any(k in n for k in('sternum','manubrium','xiphoid'))]; stm=np.isin(idx,st_i)&skin; pl,pr=[np.isin(idx,[i for i,n in enumerate(low) if sd in n and 'pectoralis major' in n])&skin for sd in('left','right')]
if stm.any() and min(pl.sum(),pr.sum())>1500*SC*SC:
    nr_=grow(stm,8*SC)&(pl|pr); yb_=np.percentile(np.where(nr_)[0],94); low_=stm&(np.mgrid[0:H,0:W][0]>yb_); stm=stm&~low_; ja=nearest(np.isin(G0,[gid['absL'],gid['absR']])&skin,1) if np.isin(G0,[gid['absL'],gid['absR']]).any() else None
    if ja is not None: G0=np.where(low_,G0[ja],G0)
    dl_,dr_=[cv2.distanceTransform((~m).astype(np.uint8),2,5) for m in(pl,pr)]; G0=np.where(stm,np.where(g((dl_-dr_)*1.,9*SC)<0,gid['pecL'],gid['pecR']),G0)
# scraps of a muscle that peek out between others are given to whatever surrounds them
bad=np.zeros((H,W),bool)
for l in np.unique(G0[skin]):
    if l==0: continue
    n_,l_,st_,_=cv2.connectedComponentsWithStats(((G0==l)&skin).astype(np.uint8)); lim=(260 if names[l][:2] in('to','hf') else 24000 if names[l][:4]=='trap' else 5200)*SC*SC
    bad|=np.isin(l_,[i for i in range(1,n_) if st_[i,4]<lim])
if bad.any(): iy,ix=nearest(skin&~bad,1); G0=np.where(bad&skin,G0[iy,ix],G0)
# where the two traps cross at the spine their tips swap sides: each side keeps its main piece, the rest goes to the nearest one
tr=[gid[k] for k in('trapL','trapR')]; mt_=np.isin(G0,tr)&skin
if all(((G0==l)&skin).sum()>9000*SC*SC for l in tr):
    kp=np.zeros((H,W),bool)
    for l in tr: n_,l_,st_,_=cv2.connectedComponentsWithStats(cv2.erode(((G0==l)&skin).astype(np.uint8),el(7*SC))); kp|=l_==(1+int(np.argmax(st_[1:,4])))
    iy,ix=nearest(kp,1); G0=np.where(mt_&~kp,G0[iy,ix],G0)
# smooth the map: each border becomes one calm curve
labs=[l for l in np.unique(G0[skin]) if l and (G0[skin]==l).sum()>260*SC*SC]; sk=holes(cv2.morphologyEx(skin.astype(np.uint8),cv2.MORPH_CLOSE,el(4*SC))>0,int(6000*SC*SC)); best=np.zeros((H,W),np.float32); G=np.zeros((H,W),int)
for l in labs:
    r=names[l][:-1]; b=g((G0==l)&skin,(5 if r[:2]=='to' or r[:2]=='hf' else 9 if r in('hand','head','foot') else 17)*SC); w=b>best; best[w]=b[w]; G[w]=l
G=np.where(grow(sk,10*SC),G,0)
# ---- light levels: old painting + clean planes from the smoothed form
Ld=np.array([float(v) for v in os.environ.get('LIGHT','-.62,-.46,.64').split(',')]); ca,sa=math.cos(AZ),math.sin(AZ); Ld=np.array([Ld[0]*ca-Ld[1]*sa,Ld[0]*sa+Ld[1]*ca,Ld[2]]); Ld/=np.linalg.norm(Ld)
nrm=nr/np.maximum(np.linalg.norm(nr,axis=2,keepdims=True),1e-3); NS=np.zeros((H,W,3),np.float32); NF=np.zeros((H,W,3),np.float32)
for l in labs:
    m=(G==l)&skin; w1=np.maximum(g(m,20*SC),1e-4); w2=np.maximum(g(m,8*SC),1e-4); r=G==l
    a1=np.dstack([g(np.where(m,nrm[...,k],0),20*SC)/w1 for k in range(3)]); a2=np.dstack([g(np.where(m,nrm[...,k],0),8*SC)/w2 for k in range(3)]); NS[r]=a1[r]; NF[r]=a2[r]
NS/=np.maximum(np.linalg.norm(NS,axis=2,keepdims=True),1e-3); dl=NS@Ld
# ---- anime light: one big shadow shape from real sunlight on the model, deepest tone only in creases, small sharp highlights
LT=rd(base+'_l.png',0).astype(np.float32)/255; AO=rd(base+'_ao.png',0).astype(np.float32)/255
aL,aR=[(G==gid[k])&(skin) for k in('absL','absR')]; bd=grow(aL,2)&grow(aR,2)&(aL|aR); ABS=bd.sum()>260*SC and min(aL.sum(),aR.sum())>9000*SC*SC
AREA=np.zeros((H,W),int)                                      # muscles without a line between them share one shaded area
JO={'head':1,'neck':1,'trap':1}; JO.update({'pec':1,'delt':1,'abs':2,'obl':2} if ABS else {}); BACK=AZ>2.2; JO.update({'trap':3,'back':3,'lat':3,'obl':3,'neck':3,'head':3} if BACK else {}); LEG={'rf':1,'vl':1,'vm':1,'add':1,'ham':2 if BACK else 1,'calf':3,'sol':3,'tib':3}
for l in labs: r=names[l][:-1]; AREA[G==l]=1000+JO[r] if r in JO else 2000+LEG[r]*2+(names[l][-1]=='L') if r in LEG else l
def calmly(A,s_):                                             # smooth inside each area, never across a drawn line
    o=np.zeros((H,W),np.float32)
    for l in np.unique(AREA[AREA>0]):
        r=AREA==l; m=r&skin; ys_,xs_=np.where(r); p=int(4*s_)+2; y0_,y1_,x0_,x1_=max(ys_.min()-p,0),ys_.max()+p,max(xs_.min()-p,0),xs_.max()+p; mm=m[y0_:y1_,x0_:x1_]; b=g(np.where(mm,A[y0_:y1_,x0_:x1_],0),s_)/np.maximum(g(mm,s_),1e-3); q=o[y0_:y1_,x0_:x1_]; rr=r[y0_:y1_,x0_:x1_]; q[rr]=b[rr]
    return o
lum=src.astype(np.float32).mean(2); FORM=float(os.environ.get('FORM','8')); ao=calmly(AO,6*SC); lt=calmly(LT,FORM*SC); big_=calmly(LT,46*SC); lt=np.where(AREA==1002,calmly(LT,38*SC),lt); lt=np.where(AREA==1003,calmly(LT,26*SC),lt); lt=np.where(AREA>2000,calmly(LT,24*SC),lt); TOR=np.isin(AREA,(1002,1003)); DET=float(os.environ.get('DET','.75')); dt_=lt-big_
if ABS:                                                       # no loose dark patch right under the chest: the thin painted chest shadow does that job
    pc_=np.isin(G,[gid['pecL'],gid['pecR']]).astype(np.uint8); hh=int(170*SC); near=cv2.dilate(pc_,np.ones((hh+1,1),np.uint8),anchor=(0,hh))>0; near&=AREA==1002; n_c,cc,st_,_=cv2.connectedComponentsWithStats(((lt<.6)&(AREA==1002)).astype(np.uint8)); fixm=np.zeros((H,W),np.float32)
    for q in range(1,n_c):
        if st_[q,4]<26000*SC*SC and near[cc==q].mean()>.6: fixm[cc==q]=1
    fixm[near&(aL|aR)&(lt<.6)]=1
    fixm=np.clip(g(cv2.dilate(fixm,np.ones((int(41*SC)|1,)*2,np.uint8)),46*SC)*1.25,0,1); lt=np.where(AREA==1002,lt*(1-fixm)+np.maximum(lt,.95)*fixm,lt); dt_=lt-big_*(1-fixm)-lt*fixm
legs=np.isin(G,[gid[k+q] for k in('rf','vl','vm','add','ham','calf','sol','tib','glut') for q in'LR']); dt_=np.where(legs,calmly(LT,12*SC)-big_,dt_); lv=lt+np.where(TOR,1.0*np.clip(calmly(LT,12*SC)-big_,-.5,0),DET*np.clip(dt_,-.3,0))                    # crisp shapes: only the big shadow and the deepest dips, nothing added on the bright side
MX=np.interp(lv,[-.30,0,.10,.22,.34,.60,.93,.975],[.62,.80,1.0,1.45,1.8,2.0,2.2,2.3]).astype(np.float32); MX=np.where(ao<.62,np.minimum(MX,np.interp(ao,[.40,.62],[.1,.9])),MX); OL=np.where(lt>.42,3.,0)
# ---- props first, then skin
OUT,MED,INN=10*SC,7.4*SC,6.8*SC
if os.path.basename(base)[0]=='s':                                          # standing: the cloth runs in one calm curve from waistband to hem
    ys_=np.where(shorts.any(1))[0]; shorts=shorts.copy(); n_=len(ys_)
    for sd in((1,) if 1.0<AZ<2.1 else (1,-1)):
        xr_=(W-1-np.argmax(shorts[ys_][:,::-1],1) if sd>0 else np.argmax(shorts[ys_],1)).astype(float)*sd; hl=[]
        for p_ in zip(ys_.tolist(),xr_.tolist()):
            while len(hl)>1 and (hl[-1][1]-hl[-2][1])*(p_[0]-hl[-2][0])<=(p_[1]-hl[-2][1])*(hl[-1][0]-hl[-2][0]): hl.pop()
            hl.append(p_)
        hx=np.interp(ys_,[p_[0] for p_ in hl],[p_[1] for p_ in hl]); tg=.30*hx+.70*xr_; k=int(45*SC)*2+1; tg=np.convolve(np.pad(tg,k,mode='reflect',reflect_type='odd'),np.ones(2*k+1)/(2*k+1),'valid'); tg=np.maximum(tg,xr_)*sd; xr_=xr_*sd
        for y_,u_,v_ in zip(ys_,xr_.astype(int),tg.astype(int)): shorts[y_,min(u_,v_):max(u_,v_)+1]=True
SQ=cont(holes(shorts,int(4000*SC*SC)),3*SC,9*SC,int(3000*SC*SC)); SK=cont(sk,3*SC,8*SC,int(700*SC*SC))
for q in(SQ,): edge(q,OUT)

BIG=4200                                                       # anything smaller than this is noise, not design
fill(SK,TON[0][1]); clip(SK); rg_=grow(sk,8)
for t,kk in TON[1:]: fill(cont((MX>t)&rg_,2.6*SC,2.4*SC,int(BIG*SC*SC),1.*SC),kk)      # first over the whole body so no seam can show through
GM=['head','neck','trap']+(['pec','delt'] if ABS else [])                 # face, neck and upper chest are shaded as one area, so nothing shows where they meet
GS=G.copy()
for k_ in GM:
    for q_ in 'LR':
        if k_+q_ in gid: GS[GS==gid[k_+q_]]=gid['neckL']
GS=GS                                                                                                       # front and side abs share one shaded area, so no seam between them
if ABS:
    for q_ in 'LR': GS[GS==gid['obl'+q_]]=gid['abs'+q_]
for l in labs:                                                 # each muscle is shaded inside its own border, so the planes end exactly on the lines
    m=(GS==l)&rg_
    if not m.any(): continue
    Q=cont(grow(m,1),1.2,2*SC,60); clip(Q)
    X_=np.where(m,MX,g(np.where(m,MX,0),5*SC)/np.maximum(g(m,5*SC),1e-3))
    for t,kk in TON[1:]:
        f=holes((X_>t)|~grow(m,6),int(BIG*SC*SC))&grow(m,6); fill(cont(f,2.6*SC,2.4*SC,int(BIG*SC*SC),1.*SC),kk)
    c.restore()
skr=np.zeros((H,W),np.uint8); [cv2.fillPoly(skr,[np.round(q).astype(np.int32)],1) for q in SK]; fgr=grow(fg&~skin,3)
rim=(OL>2.0)&(skr>0)&~(cv2.warpAffine(skr,np.float32([[1,0,-16*SC],[0,1,12*SC]]),(W,H))>0)&grow(~(fg|(skr>0)),30*SC)&~fgr&~np.isin(G,[gid[k] for k in names if (k[:-1] in('foot','hand') or k[:2]=='hf') and k in gid]); fill(cont(rim,2.2*SC,4*SC,int(1500*SC*SC),3*SC),'hi')
# ---- finish: warm glow where light turns to shadow, bounce light inside the shadow, soft bloom round the highlights
S.flush(); px=np.frombuffer(S.get_data(),np.uint8).reshape(H,-1,4); im=cv2.medianBlur(px[:,:W,:3].copy(),max(3,int(9*SC)|1)); im=np.where((rim>0)[...,None],px[:,:W,:3],im).astype(np.float32); on_=g(skr,.8)[...,None]*(~eye)[...,None]; col=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
Yl=im@np.array([.114,.587,.299],np.float32); shd=((Yl<150)&(skr>0)).astype(np.uint8); d_=cv2.distanceTransform(shd,cv2.DIST_L2,5); lit_=(skr>0)&(shd==0); near=cv2.distanceTransform((~lit_).astype(np.uint8),cv2.DIST_L2,5)
def mixc(w,h): global im; w=(np.clip(w,0,1)[...,None])*on_; im=im*(1-w)+col(h)*w
st=lambda x,a,b:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); fine=calmly(LT,4.5*SC); fine=np.where(TOR|(AREA>2000),calmly(LT,10*SC),fine); fine=np.where(AREA==1003,calmly(LT,13*SC),fine); dfin=fine-big_
F2=np.array([-Ld[0]*.8,-Ld[1]*.2,.35]); back_=np.array([math.sin(AZ),-math.cos(AZ),0]); F2=F2+back_*.75; F2/=np.linalg.norm(F2); fl_=calmly(np.clip(nrm@F2,0,1),5*SC); flb=calmly(np.clip(nrm@F2,0,1),40*SC); dfl=fl_-flb       # a weak second light, so muscles still read inside the shadow
S1=g(shd,1.0); L1=1-S1
if ABS:                                                       # the stomach faces a little away from the light: bring it up to the same brightness as the chest
    q_=lambda k_:(lambda v_:np.percentile(v_,65) if v_.size>200 else 0.)(fine[np.isin(G,[gid[k_+'L'],gid[k_+'R']])&(shd==0)&skin]); lift=float(np.clip(q_('pec')-q_('abs'),0,.13)); tw_=calmly((AREA==1002).astype(np.float32),2*SC)*g(AREA==1002,14*SC); fine=np.where(AREA==1002,fine+lift*tw_,fine); print('stomach lift',round(lift,3))
mixc(L1*st(fine,.58,1.02)*.78,'#f9d968'); mixc(L1*st(-dfin,.02,.16)*.90,'#b87610'); mixc(L1*st(fine,.86,1.0)*st(dfin,.02,.14)*np.where(AREA==1002,.32,.75),'#fff0a6')
if ABS:                                                       # the trunk is round: both sides roll into shade, the front stays bright
    fc=calmly(np.clip(nrm[...,0]*sa-nrm[...,1]*ca,0,1),11*SC); rl=st(1-fc,.10,.55)*(AREA==1002); mixc(L1*rl*.80,'#b87610'); mixc(L1*st(1-fc,.38,.75)*(AREA==1002)*.55,'#8f500a')
mixc(S1*.30,'#8f500a'); mixc(S1*st(-dfl,.02,.15)*.75,'#7a4c07'); mixc(S1*st(dfl,.015,.13)*.55,'#cf8f25'); mixc(S1*st(.93-ao,.05,.35)*.8,'#6b4105')
mixc(S1*np.exp(-(near/(8*SC))**2)*.55,'#d4780f')
if ABS: mixc(S1*st(1-fc,.35,.85)*(AREA==1002)*.55,'#6b4105')
yy_=np.mgrid[0:H,0:W][0]/H; im=im*(1-(on_*np.clip((yy_-.45)/.55,0,1)[...,None]*.10))
buf_=np.array(px); buf_[:,:W,:3]=np.clip(im,0,255).astype(np.uint8); bb_=bytearray(buf_.tobytes()); keep.append(bb_); c.save(); c.set_source_surface(cairo.ImageSurface.create_for_data(bb_,cairo.FORMAT_RGB24,W,H,buf_.shape[1]*4)); c.paint(); c.restore()
# ---- fold depth: where the surface dips, seen from the camera. Lines follow it, press harder where it is deep and lift off where it is flat
nxv=calmly(nrm[...,0]*ca+nrm[...,1]*sa,3.5*SC); nzv=calmly(nrm[...,2],3.5*SC); FOLD=np.zeros((H,W),np.float32)
sx,sy=[g(np.where(skin,q_,0),4*SC)/np.maximum(g(skin,4*SC),1e-2) for q_ in(nrm[...,0]*ca+nrm[...,1]*sa,nrm[...,2])]; FOLD=-(cv2.Sobel(sx,cv2.CV_32F,1,0,ksize=3)-cv2.Sobel(sy,cv2.CV_32F,0,1,ksize=3))/8*SC; FOLD=g(np.where(skin,FOLD,0),3*SC); FS=np.percentile(FOLD[skin],98.5)+1e-6; FOLD=np.clip(FOLD/FS,-.5,1.6)
def follow(q,reach=17):                                        # slide a line sideways into the real groove
    T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; Nn=np.stack([-T[:,1],T[:,0]],1); of=np.linspace(-reach,reach,2*int(reach)+1)*SC; Pp=q[:,None]+Nn[:,None]*of[None,:,None]; X=np.clip(np.round(Pp).astype(int),0,[W-1,H-1]); sc_=FOLD[X[...,1],X[...,0]]-.55*(of/(reach*SC))**2; k=max(2,int(9*SC)); sc_=np.stack([np.convolve(np.pad(sc_[:,j],k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid') for j in range(sc_.shape[1])],1); w_=np.exp(sc_*9); mv=(w_*of).sum(1)/w_.sum(1); q2=smooth(q+Nn*mv[:,None],9*SC,False); X=np.clip(np.round(q2).astype(int),0,[W-1,H-1]); return q2,FOLD[X[:,1],X[:,0]]
# ---- lines: one per border, weight follows the depth of the crease
def crease(p,t):                                               # how sharply the surface turns across the line
    n=np.array([-t[1],t[0]]); a,b=[p+s*n*9*SC for s in(1,-1)]; f=lambda q:NF[int(np.clip(q[1],0,H-1)),int(np.clip(q[0],0,W-1))]; return np.linalg.norm(f(a)-f(b))
def stroke(q,ww):
    T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2; L=np.r_[q+M,(q-M)[::-1]]+.5; c.set_source_rgb(*rgb(PAL['ink'])); c.set_fill_rule(0); c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.fill(); c.set_fill_rule(1)
GD=G.copy()
if ABS:
    for q_ in 'LR': GD[GD==gid['obl'+q_]]=gid['abs'+q_]
def runs(a,b):                                                 # border between two groups as ordered curves
    o=[]
    for q in find_contours(np.pad(g(GD==a,1.0),2),.5):
        q=q[:,::-1]-2; X=np.clip(np.round(q).astype(int),0,[W-1,H-1]); on=grow(GD==b,2.5)[X[:,1],X[:,0]]&(skr[X[:,1],X[:,0]]>0)
        if not on.any(): continue
        if on.all(): o.append(q); continue
        s=np.argmin(on); on=np.roll(on,-s); q=np.roll(q,-s,0); d=np.diff(np.r_[0,on.astype(int),0]); o+=[q[i:j] for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0])]
    return [q for q in o if np.linalg.norm(np.diff(q,axis=0),axis=1).sum()>(22 if names[a][:2]=='to' or 'hf' in(names[a][:2],names[b][:2]) else 55)*SC]
def taper(q,w,a=.35,b=.5):
    q=smooth(resamp(np.array(q,float),2.,False),7*SC,False); t=np.linspace(0,1,len(q)); stroke(q,w*np.minimum(np.clip(t/a,0,1),np.clip((1-t)/b,0,1))**.7+.4*SC)
# toes: short cuts between neighbouring toe tips, running back into the foot
for sd in('left','right'):
    tp=[]
    for tn in('big','second','third','fourth','little'):
        mm=np.isin(idx,[i for i,n in enumerate(low) if 'phalanx' in n and sd+' '+tn+' toe' in n])
        if mm.sum()>90*SC*SC: y_,x_=np.where(mm); tp.append((x_.mean(),y_.mean()))
    mt=np.isin(idx,[i for i,n in enumerate(low) if sd in n and ('metatarsal' in n or 'cuneiform' in n)])
    if len(tp)<3 or mt.sum()<200*SC*SC: continue
    y_,x_=np.where(mt); mc=np.array([x_.mean(),y_.mean()]); tp=np.array(tp); d=mc-tp.mean(0); d/=np.linalg.norm(d)+1e-6
    for p_,q_ in zip(tp,tp[1:]):
        if np.linalg.norm(p_-q_)<9*SC: continue
        m_=(p_+q_)/2; taper([m_-d*26*SC,m_,m_+d*26*SC],INN*.95,.05,.8)
adj=set()
for dy,dx in((0,3),(3,0)):
    a,b=GD[:H-dy,:W-dx],GD[dy:,dx:]; m=(a!=b)&(a>0)&(b>0); adj|={tuple(sorted(p)) for p in np.unique(np.stack([a[m],b[m]],1),axis=0).tolist()}
FINE={'fore','forx','fflx','foot','sol','tib','calf','add','vm','vl','rf','ham','glut','back'}
for a,b in sorted(adj):
    ra,rb=names[a][:-1],names[b][:-1]
    if 'head' in(ra,rb) or 'neck' in(ra,rb): continue                                       # no lines on the neck in any view: they read as a collar
    if ABS and {ra,rb}=={'abs','obl'}: continue
    if BACK and {ra,rb}<={'trap','back','lat'} and ra!=rb: continue                        # the back is modelled now: shading shows it, no loose strokes
    if BACK and ra==rb and ra in('trap','back'): continue
    if ABS and AZ<1.2 and 'glut' in(ra,rb) and {ra,rb}&{'obl','abs','lat'}: continue        # no stray hook at the hip
    if AZ<2.2 and {ra,rb}=={'neck','pec'}: continue                                         # no lines over the top of the chest, they read as straps
    if ABS and 'back' in(ra,rb) and AZ<2.2: continue
    if ABS and {ra,rb} in({'pec','trap'},{'delt','trap'},{'neck','trap'}): continue
    if 'foot' in(ra,rb) and not(ra[:2]=='to' or rb[:2]=='to'): continue
    if (ra[:2]=='to')!=(rb[:2]=='to'): continue
    toe=ra[:2]=='to'; fin='hf' in(ra[:2],rb[:2])                                             # fin: between the fingers of a fist
    if fin and not {ra[:2],rb[:2]}<={'hf','ha'} or fin and 'hand' in(ra,rb) and 'hft' not in(ra,rb): continue
    PY=np.where(np.isin(G,[gid['pecL'],gid['pecR']]))[0] if ABS else None
    for q in runs(a,b):
        if ABS and 'head' not in(ra,rb) and not {ra,rb}&{'fore','forx','fflx','hand','hfa','hfb','hfc','hfd','hft'} and len(PY) and q[:,1].max()<np.percentile(PY,1)+.22*np.ptp(PY): continue      # nothing drawn between the neck and the chest
        if ABS and {ra,rb}=={'delt','pec'}: q=q[q[:,1]>q[:,1].min()+.55*np.ptp(q[:,1])]        # only the lower half, by the armpit
        if len(q)<8: continue
        arm_=bool({ra,rb}&{'bic','tri'} and {ra,rb}&{'obl','abs','lat'})                 # side of the body against the arm: one calm sweep
        q=resamp(q,2.,False); q=resamp(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),4.*SC,False)[:,0].astype(float),2.,False); q=smooth(q,(34 if {ra,rb} in({'pec','abs'},{'pec'},{'pec','neck'}) else 7 if fin else 42 if arm_ else 17)*SC,False); n=len(q)
        if n<14: continue
        if {ra,rb}&{'fore','forx','fflx','bic','tri'} and not {ra,rb}&{'pec','delt','lat','obl','abs','back'}:                                             # forearm lines never curl back on themselves at the elbow: cut the hooked end
            t_=np.gradient(q,axis=0); d_=t_/(np.linalg.norm(t_,axis=1,keepdims=True)+1e-9); md_=np.median(d_,0); d_=d_@(md_/(np.linalg.norm(md_)+1e-9))-.30; lo_,hi_=0,n
            bad=np.where(d_<=0)[0]
            if len(bad):
                g_=np.split(np.where(d_>0)[0],np.where(np.diff(np.where(d_>0)[0])>1)[0]+1); k_=max(g_,key=len); lo_,hi_=k_[0],k_[-1]+1
            q=q[lo_:hi_]; n=len(q)
            if n<14: continue
        T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; s=np.array([crease(p,t) for p,t in zip(q,T)]); k=max(3,int(26*SC)); s=np.convolve(np.pad(s,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid'); X=np.clip(np.round(q).astype(int),0,[W-1,H-1]); dark=np.clip(1.15-MX[X[:,1],X[:,0]],0,1); dark=np.convolve(np.pad(dark,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid')
        w=MED if not({ra,rb}&FINE) else INN; t=np.linspace(0,1,n)
        if toe: ww=np.full(n,INN*.8); end=np.minimum(np.clip(np.minimum(t,1-t)*n*2/(34*SC),0,1)**.8+.45,1); ww=ww*end
        elif fin: q,dp=follow(q,5); dp=np.convolve(np.pad(dp,4,mode='edge'),np.ones(9)/9,'valid'); ww=INN*(.55+.95*np.clip(dp/.9,0,1))*(np.clip((dp-.45)/.3,0,1) if 'hand' in(ra,rb) else 1)*np.clip(np.minimum(t/.25,(1-t)/.35),.08,1)**.7      # fingers: pressed in the gaps, lifted at the ends
        else:
            mid_=ra==rb and ra in('pec','abs','lat','trap','back','glut') or {ra,rb}<={'lat','trap','back'} and ra[:1]==rb[:1] and names[a][-1]!=names[b][-1]
            q,dp=follow(q,10 if mid_ else 6 if arm_ else 17); X=np.clip(np.round(q).astype(int),0,[W-1,H-1]); dp=dp+.45*np.clip(1-lt[X[:,1],X[:,0]]/.5,0,1)*(dp>.05)+.5*np.clip((.85-ao[X[:,1],X[:,0]])/.4,0,1); k=max(3,int((20 if mid_ else 14)*SC)); dp=np.maximum(dp,.55) if {ra,rb} in({'pec','abs'},{'pec','obl'}) and ABS else dp; dp=np.maximum(dp,.42) if arm_ else dp; dp=np.convolve(np.pad(dp,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid')
            lg_=bool({ra,rb}&{'rf','vl','vm','add','ham','glut','calf','sol','tib'}); lo_,hi_=(.34,1.15) if mid_ else (.27,1.05) if lg_ else (.16,.95); pr=np.clip((dp-lo_)/(hi_-lo_),0,1); ww=np.where(pr>0,w*(.30+1.45*pr**.85),0); ww[ww<w*.34]=0
            if ABS and {ra,rb}=={'pec','abs'}:                       # the two chest lines lift off before they meet, no bump in the middle
                pL,pR=[grow(G==gid['pec'+k_],4) for k_ in 'LR']; yy_,xx_=np.where(pL&pR)
                if len(xx_)>20: xm_=np.median(xx_[yy_>np.percentile(yy_,75)]); ww=ww*np.clip((np.abs(q[:,0]-xm_)-14*SC)/(90*SC),0,1)**.8
            if ra==rb=='abs':                                        # no line down the stomach: a short stroke under the chest, a navel, the rest is shading
                if q[0,1]>q[-1,1]: q=q[::-1].copy(); ww=ww[::-1].copy()
                fr=(q[:,1]-q[0,1])/max(np.ptp(q[:,1]),1); ww=np.where(fr<.15,np.maximum(ww,w*.8),0)
                if n>60 and ABS:
                    kn=int(np.argmin(np.abs(fr-.70))); p0=q[kn]; tn=q[min(kn+8,n-1)]-q[max(kn-8,0)]; tn=tn/(np.linalg.norm(tn)+1e-9); sdv=np.array([tn[1],-tn[0]]); tt=np.linspace(-1,1,40); nq=p0+tn*(tt*19*SC)[:,None]+sdv*((1-tt**2)*5*SC)[:,None]; stroke(nq,(1-np.abs(tt)**2.2)*11*SC*(1.15-.35*tt)+.6*SC)
            on=ww>0; d=np.diff(np.r_[0,on.astype(int),0])
            for i_,j_ in zip(np.where(d==1)[0],np.where(d==-1)[0]): m_=j_-i_; e_=np.arange(m_)/max(m_-1,1); ww[i_:j_]*=np.clip(np.minimum(e_/.30,(1-e_)/.38),0.04,1)**.75                            # every stroke starts thin, swells and lifts off
        on=ww>0; d=np.diff(np.r_[0,on.astype(int),0])
        for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            if (j-i)*2>(150 if fin and 'hand' in(ra,rb) else 18 if toe or fin else 36 if ra==rb=='abs' else 95 if {ra,rb}<={'back','lat','trap'} else 92)*SC: stroke(q[i:j],ww[i:j])
c.restore()
for q in SK:                                                   # outline: heavy on the side away from the light and underneath, light where the light hits
    q=smooth(resamp(np.array(q,float),2.,True),3*SC); T=np.roll(q,-1,0)-np.roll(q,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; ar=np.sign(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1))) or 1; No=np.stack([T[:,1],-T[:,0]],1)*ar; f_=No@np.array([.62,.78]); k=int(22*SC)+1; f_=np.convolve(np.r_[f_[-k:],f_,f_[:k]],np.ones(2*k+1)/(2*k+1),'valid'); wo=OUT*np.interp(f_,[-1,-.2,.5,1],[.62,.80,1.25,1.5]); M_=No*(wo[:,None]/2); c.set_source_rgb(*rgb(PAL['ink'])); c.set_fill_rule(1)
    for b_ in range(0,len(q),400): ii=np.arange(b_,min(b_+402,len(q)+1))%len(q); Lp=np.r_[q[ii]+M_[ii],(q[ii]-M_[ii])[::-1]]+.5; c.set_fill_rule(0); c.move_to(*Lp[0]); [c.line_to(*p) for p in Lp[1:]]; c.close_path(); c.fill()
    c.set_fill_rule(1)
fill(SQ,'#15171d'); clip(SQ); ls=g(np.where(shorts,LT,0),11*SC)/np.maximum(g(shorts,11*SC),1e-3); fill(cont(shorts&(ls>.72),12*SC,18*SC,int(30000*SC*SC),5*SC),'#20232b'); fill(cont(shorts&(ls<.30),7*SC,12*SC,int(5000*SC*SC),5*SC),'#090a0d'); fill(cont(np.isin(idx,[i for i,n in enumerate(low) if 'waistband' in n]),2*SC,4*SC,900),'#24272f'); c.restore(); edge(SQ,OUT*.9); bd=np.isin(idx,[i for i,n in enumerate(low) if 'waistband' in n]); clip(SQ); [edge(cont(bd,2*SC,6*SC,int(2000*SC*SC)),INN)]; c.restore()
# ---- eyes, then hair over them
if eye.any():
    E=cont(eye,.8,0,30,1.2); 
    for q in E: x,y=q.mean(0); R=46*SC; rg=cairo.RadialGradient(x,y,4,x,y,R); rg.add_color_stop_rgba(0,1,1,1,.5); rg.add_color_stop_rgba(1,1,1,1,0); clip(SK); c.arc(x,y,R,0,7); c.set_source(rg); c.fill(); c.restore()
    edge(E,2.6*SC); fill(E,'eye')
if os.environ.get('OLDHAIR'):
    hm=holes(cv2.morphologyEx(hair.astype(np.uint8),cv2.MORPH_OPEN,el(1.5))>0,int(2600*SC*SC)); HQ=[tips(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),3.6*SC,True)[:,0].astype(float),26*SC,7*SC) for q in cont(hm,.8,0,int(900*SC*SC))]
    paint(HQ,hair); clip(HQ); c.push_group(); hl=g(np.where(hair,lum,0),2*SC)/np.maximum(g(hair,2*SC),1e-3); fill(cont((hl>31)&hair,1.6*SC,2*SC,int(500*SC*SC),1.5*SC),'hair3'); c.pop_group_to_source(); c.paint_with_alpha(.2); c.restore(); edge(HQ,MED*.95,0)
elif hair.any() and os.path.exists(sys.argv[1]+'_h.png'):                          # mod cut: its own flat tones, laid along the strands
    SC_=SC; SC=float(os.environ.get('HSC',SC))
    from hair_shade import *; H_=cv2.imread(sys.argv[1]+'_h.png')[...,2::-1].astype(np.float32)/255; ys_,xs_=np.where(hair); y0,y1,x0,x1=max(ys_.min()-8,0),ys_.max()+9,max(xs_.min()-8,0),xs_.max()+9; w_=np.maximum(g(hair,1.3*SC),1e-3)
    if H_.shape[:2]!=hair.shape: H_=cv2.resize(H_,hair.shape[::-1],interpolation=cv2.INTER_AREA)
    H_=np.dstack([g(np.where(hair,H_[...,k],0),1.3*SC)/w_ for k in range(3)]); L_=level(H_,g(np.where(hair,nrm[...,0]*ca+nrm[...,1]*sa,0),1.3*SC)/w_)
    HQ=cont(hair,1.1*SC,.9*SC,int(60*SC*SC),.35*SC); fill(HQ,BASE); path(HQ); c.set_source_rgb(*rgb(BASE)); c.set_line_width(4.4*SC); c.set_line_join(0); c.set_miter_limit(6); c.stroke(); clip(HQ); fill(cont(hair&(L_>CUT[0]),.7*SC,.8*SC,int(70*SC*SC),.6*SC),T1); fill(cont(hair&(L_>CUT[1]),.7*SC,.8*SC,int(70*SC*SC),.6*SC),T2); c.restore()
    SC=SC_
else:
    hm=holes(cv2.morphologyEx(hair.astype(np.uint8),cv2.MORPH_OPEN,el(1.5))>0,int(2600*SC*SC)); HQ=[tips(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),3.6*SC,True)[:,0].astype(float),26*SC,7*SC) for q in cont(hm,.8,0,int(900*SC*SC))]
    if hair.any():                                                  # the same messy strands, but black with a few clean streaks of shine that follow them, no grey mush
        hn=[g(np.where(hair,q_,0),2.6*SC)/np.maximum(g(hair,2.6*SC),1e-3) for q_ in(nrm[...,0]*ca+nrm[...,1]*sa,nrm[...,2],nrm[...,0]*sa-nrm[...,1]*ca)]; tn=-.42*hn[0]+.66*hn[1]+.50*hn[2]; sh_=g(np.where(hair,LT,0),3*SC)/np.maximum(g(hair,3*SC),1e-3)
        fill(HQ,'#0a0b0f'); clip(HQ); fill(cont(hair&(tn>.52)&(sh_>.10),1.4*SC,2.2*SC,int(260*SC*SC),1.2*SC),'#101218'); fill(cont(hair&(tn>.80)&(sh_>.35),1.4*SC,2.2*SC,int(240*SC*SC),1.2*SC),'#252b38'); c.restore(); edge(HQ,MED*.95,0)
S.flush(); im=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3]; cv2.imwrite(out,im); print(out,'groups',len(labs),'borders',len(adj))
