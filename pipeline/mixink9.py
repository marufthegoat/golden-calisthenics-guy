# The "mix" look for any view or pose of the gold model. python3 mixink.py base out.png [az_degrees]
# reads base.png (old painted shading), base_id.png + base_ids.json (muscle ids), base_n.png (surface direction)
import sys,os,json,math,cv2,numpy as np,cairocffi as cairo
from skimage.measure import find_contours
base,out=sys.argv[1],sys.argv[2]; AZ=math.radians(float(sys.argv[3]) if len(sys.argv)>3 else 0); SC=float(os.environ.get('SC','.62'))     # SC: drawing scale, 1 = the thumbnail
src=cv2.imread(base+'.png'); H,W=src.shape[:2]; idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json')); nr=cv2.imread(base+'_n.png').astype(np.float32)[...,::-1]/255*2-1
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
P_=np.interp(dl,[-.12,.10,.30,.50,.80,.95],[0,.35,1.0,1.75,2.4,3.1]).astype(np.float32)
lum=src.astype(np.float32).mean(2); iy,ix=nearest(skin&~eye,3); OL=np.interp(lum[iy,ix],[68,106,146,185,215],[0,1,2,3,3.6]).astype(np.float32); k=int(23*SC)|1; OL=g(cv2.medianBlur(np.clip(OL*50,0,255).astype(np.uint8),k),2.4*SC)/50
WO=float(os.environ.get('WO','.72')); calm=np.isin(G,[gid['absL'],gid['absR'],gid['oblL'],gid['oblR']]); OL=np.where(calm,g(OL,4*SC),OL); MX=WO*OL+(1-WO)*P_
wide=np.isin(G,[gid[k+q] for k in('lat','trap','back','obl') for q in'LR']); MX=np.where(wide,g(MX,3*SC),MX)      # big flat muscles: one calm shadow edge
# ---- abs as six rounded blocks: light on the upper side facing the light, core shadow underneath, deep grooves between them
aL,aR=[(G==gid[k])&(skin) for k in('absL','absR')]; bd=grow(aL,2)&grow(aR,2)&(aL|aR); ABS=False
if bd.sum()>260*SC and min(aL.sum(),aR.sum())>9000*SC*SC:
    ABS=True; by,bx=np.where(bd); A_=np.polyfit(by,bx,2); Y_,X_=np.mgrid[0:H,0:W].astype(np.float32); xc=np.polyval(A_,Y_); sl=np.polyval(np.polyder(A_),by.mean()); s0,s1=np.percentile(by,[1,99]); ab=aL|aR
    y1=np.where(ab)[0].max(); y0=np.where(ab)[0].min(); y0=max(y0,s0); T_=(Y_+sl*(X_-xc)*.9-y0)/(y1-y0)                        # 0 under the chest, 1 at the waistband, rows square to the spine
    D=X_-xc; wid={}
    for sd_,m in((1,D>0),(-1,D<=0)):
        w_=np.zeros(H,np.float32); mm=ab&m
        for y in range(int(y0),int(y1)+1): r=np.abs(D[y][mm[y]]); w_[y]=np.percentile(r,98) if len(r)>4 else 0
        ok=w_>0; w_=np.interp(np.arange(H),np.where(ok)[0],w_[ok]) if ok.any() else w_+1; k9=int(60*SC)*2+1; wid[sd_]=np.convolve(np.pad(w_,k9//2,mode='edge'),np.ones(k9)/k9,'valid')
    wid={k:v_*.86 for k,v_ in wid.items()}                                              # smaller blocks
    q_=np.abs(D)/np.maximum(np.where(D>0,wid[1][:,None],wid[-1][:,None]),1)                                                    # 0 on the centre line, 1 at the outer edge
    T_=T_+.035*q_**2-np.where(D>0,.010,0)                                                                                      # cuts curve up towards the ribs, the two sides are not mirror images
    cuts=[-.02,.245,.455,.665,1.45]; v=np.zeros((H,W),np.float32); lowb=T_>=.665
    for a_,b_ in zip(cuts,cuts[1:]): m=(T_>=a_)&(T_<b_); v[m]=((T_-a_)/(b_-a_)*2-1)[m]
    u=(q_*2-1)*1.0; us=u*np.where(D>0,1,-1); r=(np.abs(u)**2.6+np.abs(v)**2.6)**(1/2.6); away=(us*.55+v*.84)/np.maximum(np.hypot(us,v),1e-3)      # +1 on the side turned from the light
    S_=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    lev=2.06+.42*S_(r,.30,.72)*(1-S_(r,.86,.98))*np.clip(-away-.25,0,1)*1.25-1.75*S_(r,.50,.95)*np.clip(away+.10,0,1)-1.05*S_(r,.93,1.10)*np.where((u>.55)&(np.abs(v)<.6),np.where(D>0,.45,1.15),1)
    fl=np.where(lowb,np.clip(1-(T_-.665)/.13,0,1),1); lev=2.02+(lev-2.02)*fl+np.where(lowb,-.45*S_(np.abs(q_-.02),.0,.16)*0,0)
    AK=float(os.environ.get('ABK','.62')); lev=2.02+(lev-2.02)*AK*(1-.35*np.clip((T_-.45)/.3,0,1)); P6=g(np.where(ab,P_,0),50*SC)/np.maximum(g(ab,50*SC),1e-3); AM=lev+(P6-1.75)*.75; rim_=S_(q_,.97,1.08); MX=np.where(ab,(.90*AM+.10*MX)*(1-rim_*.5)+MX*rim_*.5,MX); MX=np.where(grow(ab,10*SC)&skin,g(MX,3.5*SC),MX); SEAM=True
# ---- side abs: a few soft slanted fingers on the ribs, then one calm oblique above the hip. Shading only, no lines
SS_=lambda x,a,b:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
OB=float(os.environ.get('OBL','.60')); abA=np.isin(G,[gid['absL'],gid['absR']])&skin; obA=np.isin(G,[gid[k+q] for k in('obl',) for q in'LR'])&skin
if OB and abA.sum()>4000*SC*SC and abs(AZ)<2.2:
    Yy,Xx=np.mgrid[0:H,0:W].astype(np.float32); ya=np.where(abA)[0]; t0,t1=(y0,y1) if ABS else np.percentile(ya,[.5,99.5]); mid=np.polyval(A_,np.arange(H)) if ABS else None
    rows=np.arange(int(t0),int(t1)+1); pad_=lambda w_,k:np.convolve(np.pad(w_,k//2,mode='edge'),np.ones(k)/k,'valid')
    for sg in(1,-1):
        ed=np.full(H,np.nan); wd=np.full(H,np.nan)
        for y in rows:
            xa=np.where(abA[y])[0]; xo=np.where(obA[y])[0]
            if len(xa)<3 or len(xo)<6: continue
            if ABS: e_=mid[y]+sg*wid[sg][y]
            else: e_=xa.max() if sg>0 else xa.min()
            z=(xo-e_)*sg; z=z[z>-4]
            if len(z)<6: continue
            ed[y]=e_; wd[y]=np.percentile(z,98)
        ok=~np.isnan(ed)
        if ok.sum()<.4*len(rows): continue
        yy=np.arange(H); K=int(50*SC)*2+1; ed=pad_(np.interp(yy,yy[ok],ed[ok]),K); wd=pad_(np.interp(yy,yy[ok],wd[ok]),K); wd=np.maximum(wd,np.median(wd[ok])*.55)
        e=(Xx-ed[:,None])*sg/wd[:,None]; T=(Yy-t0)/(t1-t0)+(sl*(Xx-mid[:,None])*.9/(t1-t0) if ABS else 0); reg=obA&(e>-.05)
        if reg.sum()<3000*SC*SC: continue
        p=(T+.13*e+.05*e*e-.155)/.165; row=np.floor(p); v_=(p-row)*2-1                                  # fingers run down and in towards the abs
        on=SS_(p,-.10,.12)*(1-SS_(p,2.98,3.25)); tip=.09+.05*np.mod(row,2)                       # rounded front tips, staggered
        tp_=np.clip((tip+.20-e)/.20,0,1); bk_=np.clip((e-.52)/.34,0,1); rr=(np.abs(v_)**2.3+np.maximum(tp_,bk_)**2.3)**(1/2.3); fade=1-SS_(e,.74,1.0)
        dk=SS_(rr,.66,.98)*np.clip(.50+.80*v_+.30*tp_-.25*bk_,0,1); hi=(1-SS_(rr,.52,.86))*np.clip(.95-.55*v_,0,1)
        lit=np.clip(g(np.where(reg,MX,0),62*SC)/np.maximum(g(reg,62*SC),1e-3),.55,2.15)
        dm_=on*fade*(hi*np.interp(lit,[.6,1.3,2.1],[1.10,.75,.12])-dk*np.interp(lit,[.6,1.3,2.1],[.35,.80,1.30]))
        MX=np.where(reg,MX*(1-on*fade*.96)+lit*on*fade*.96+OB*dm_,MX)
    if ABS:                                                                               # no hard seam where the front abs meet the side
        ws_=np.exp(-((q_-1.02)/.10)**2)*((abA|obA)); MX=MX*(1-ws_)+g(MX,10*SC)*ws_
    zz=grow(obA,6*SC)&skin; MX=np.where(zz,g(MX,3.2*SC),MX)
# ---- lean cuts: each head of the shoulder, chest and arm is its own form, lit on the side facing the light and dark where it dips to the next
CUT=float(os.environ.get('CUT','1')); LEAN=[k for k in('delt','pec','bic','tri','arm','bra','fore','forx','fflx','brr','rf','vl','vm','add','ham','calf','sol','tib') if k+'L' in gid]
if CUT:
    LG=np.isin(G,[gid[k+q] for k in LEAN for q in'LR'])&skin; L2=np.array([-.72,-.69]) if AZ<2.2 else np.array([-.86,-.50]); add=np.zeros((H,W),np.float32); ni=nearest(skin&~stm,1); ix2=np.where(stm,idx[ni],idx)
    for sd in('left','right'):                                                             # the chest is one slab: no stripe under the collarbone
        pc=[i for i,n in enumerate(low) if sd in n and 'pectoralis major' in n]
        if pc: ix2=np.where(np.isin(ix2,pc),pc[0],ix2)
    for i in np.unique(ix2[LG]):
        n=low[i]; m=(ix2==i)&LG
        if i==0 or not m.any() or m.sum()<(5000 if G[m][0] in [gid[k_+q_] for k_ in('rf','vl','vm','add','ham','calf','sol','tib') for q_ in'LR'] else 1500)*SC*SC or (any(k in n for k in('hand','clavicle')) or n.split()[-1] in('ulna','radius')) and 'part' not in n: continue
        ys_,xs_=np.where(m); y_0,y_1,x_0,x_1=max(ys_.min()-90,0),ys_.max()+90,max(xs_.min()-90,0),xs_.max()+90; mm=m[y_0:y_1,x_0:x_1]; wdt=2*cv2.distanceTransform(mm.astype(np.uint8),2,5).max(); lg_=G[m][0] in [gid[k_+q_] for k_ in('rf','vl','vm','add','ham','calf','sol','tib') for q_ in'LR']; sg_=float(np.clip(wdt*.17,(9 if lg_ else 5)*SC,17*SC)); b=g(mm,sg_); gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3)/8
        e_=(gx*L2[0]+gy*L2[1])*sg_*2.5                                                      # + on the edge turned away from the light, - on the lit edge
        add[y_0:y_1,x_0:x_1]+=(.6 if lg_ else 1)*np.where(mm,-1.5*np.clip(e_,0,1)+.75*np.clip(-e_-.12,0,1),0)
    MX=np.where(LG,MX+CUT*g(add,2.2*SC),MX); MX=np.where(LG,g(MX,2.2*SC),MX)
if AZ<2.2:                                                                                # upper traps: one calm shadow where they dip behind the collarbone, no blotches
    tm_=np.isin(G,[gid[k+q] for k in('trap','neck','back') for q in'LR' if k+q in gid])&skin
    if tm_.any(): b_=g(np.where(tm_,MX,0),13*SC)/np.maximum(g(tm_,13*SC),1e-3); w_=np.isin(G,[gid['trapL'],gid['trapR'],gid['backL'],gid['backR']])&skin; MX=np.where(w_,np.maximum(b_,.62),MX)
# soft shadow under the jaw: starts where the jaw really turns under and falls onto the neck, so the chin is told by shading, not by a line
hd_=np.isin(G,[gid['headL']])&skin
if AZ<2.2 and hd_.any():
    zn_=g(np.where(hd_,nrm[...,2],0),4*SC)/np.maximum(g(hd_,4*SC),1e-3); un=(hd_&(zn_<-.40)).astype(np.uint8); un=cv2.morphologyEx(un,cv2.MORPH_OPEN,el(9*SC)); n_,l_,st_,_=cv2.connectedComponentsWithStats(un)
    if n_>1:
        k_=1+st_[1:,4].argmax()
        if st_[k_,4]>2500*SC*SC:
            m_=(l_==k_).astype(np.uint8); dn=int(20*SC); kr=np.zeros((2*dn+1,1),np.uint8); kr[:dn+1]=1; m2=cv2.dilate(m_,kr) if False else np.maximum.reduce([np.roll(m_,q_,0) for q_ in range(0,dn+1,3)]); m2=cv2.morphologyEx(np.pad(m2,60),cv2.MORPH_CLOSE,el(24*SC))[60:-60,60:-60]
            ey_=np.where(eye)
            if AZ<1.0 and len(ey_[0])>150*SC*SC:                                               # face towards us: a rounded chin, deep shadow right under it, softer shadow down the neck
                ys_,xs_=np.where(m_>0); xa,xb=np.percentile(xs_,[.5,99.5]); cx=float(np.clip((ey_[1].min()+ey_[1].max())/2,xa+.12*(xb-xa),xb-.12*(xb-xa))); X_=np.arange(W,dtype=np.float32); hw_=.5*(xb-xa); u_=np.where(X_<cx,(cx-X_)/max(cx-xa,hw_,1),(X_-cx)/max(xb-cx,hw_,1)); yt=np.percentile(ys_,2); yb=np.percentile(ys_,99); hh=yb-yt
                jaw=yb-.30*hh-.80*hh*np.clip(u_,0,1.25)**2.3; YY=np.mgrid[0:H,0:W][0].astype(np.float32)-jaw[None]; col=(X_>xa-14*SC)&(X_<xb+14*SC)
                yr=np.clip((yt-10*SC*np.ones(W)),0,H-1).astype(int); face_=np.repeat(g(MX,3*SC)[yr,np.arange(W)][None],H,0); up=hd_&(YY<0)&(np.mgrid[0:H,0:W][0]>yt-10*SC)&col[None]; MX=np.where(up,np.maximum(MX,face_),MX)       # the chin itself stays as lit as the face
                fall=lambda d:np.clip((d[None]-YY)/(7*SC),0,1)*np.clip(YY/(3*SC)+.5,0,1)*skin*col[None]
                a_=fall((62-26*np.clip(u_,0,1)**2)*SC); MX=MX*(1-a_)+np.minimum(MX,.98)*a_; a_=fall((30-20*np.clip(u_,0,1)**2)*SC); MX=MX*(1-a_)+np.minimum(MX,.25)*a_
            else: sh_=np.clip((g(m2.astype(np.float32),8*SC)-.5)*5+.5,0,1)*skin; MX=MX*(1-sh_)+np.minimum(MX,.98)*sh_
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

fill(SK,TON[0][1]); clip(SK); rg_=grow(sk,8)
for t,kk in TON[1:]: fill(cont((MX>t)&rg_,2.6*SC,2.4*SC,int(1000*SC*SC),1.*SC),kk)      # first over the whole body so no seam can show through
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
        f=holes((X_>t)|~grow(m,6),int(1000*SC*SC))&grow(m,6); fill(cont(f,2.6*SC,2.4*SC,int(1000*SC*SC),1.*SC),kk)
    c.restore()
skr=np.zeros((H,W),np.uint8); [cv2.fillPoly(skr,[np.round(q).astype(np.int32)],1) for q in SK]; fgr=grow(fg&~skin,3)
rim=(OL>2.0)&(skr>0)&~(cv2.warpAffine(skr,np.float32([[1,0,-16*SC],[0,1,12*SC]]),(W,H))>0)&grow(~(fg|(skr>0)),30*SC)&~fgr&~np.isin(G,[gid[k] for k in names if (k[:-1] in('foot','hand') or k[:2]=='hf') and k in gid]); fill(cont(rim,2.2*SC,4*SC,int(1500*SC*SC),3*SC),'hi')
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
        q=resamp(q,2.,False); q=resamp(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),4.*SC,False)[:,0].astype(float),2.,False); q=smooth(q,(34 if {ra,rb} in({'pec','abs'},{'pec'},{'pec','neck'}) else 7 if fin else 17)*SC,False); n=len(q)
        if n<14: continue
        if {ra,rb}&{'fore','forx','fflx','bic','tri'} and not {ra,rb}&{'pec','delt','lat','obl','abs','back'}:                                             # forearm lines never curl back on themselves at the elbow: cut the hooked end
            t_=np.gradient(q,axis=0); d_=t_/(np.linalg.norm(t_,axis=1,keepdims=True)+1e-9); md_=np.median(d_,0); d_=d_@(md_/(np.linalg.norm(md_)+1e-9))-.30; lo_,hi_=0,n
            bad=np.where(d_<=0)[0]
            if len(bad):
                g_=np.split(np.where(d_>0)[0],np.where(np.diff(np.where(d_>0)[0])>1)[0]+1); k_=max(g_,key=len); lo_,hi_=k_[0],k_[-1]+1
            q=q[lo_:hi_]; n=len(q)
            if n<14: continue
        T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; s=np.array([crease(p,t) for p,t in zip(q,T)]); k=max(3,int(26*SC)); s=np.convolve(np.pad(s,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid'); X=np.clip(np.round(q).astype(int),0,[W-1,H-1]); dark=np.clip(1.15-MX[X[:,1],X[:,0]],0,1); dark=np.convolve(np.pad(dark,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid')
        w=MED if not({ra,rb}&FINE) else INN; t=np.linspace(0,1,n); st_=np.clip((s-.10)/.30,0,1); ww=(w*(.80+.20*st_))*(1 if s.mean()>(.26 if w==INN else .16) or 'trap' in(ra,rb) or {ra,rb} in({'pec'},{'back','lat'}) else 0) if not(toe or fin) else np.full(n,INN*(.8 if toe else 1.)); end=np.minimum(np.clip(np.minimum(t,1-t)*n*2/(34*SC),0,1)**.8+.45,1); ww*=end; ww[ww<w*.16]=0
        on=ww>0; d=np.diff(np.r_[0,on.astype(int),0])
        for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            if (j-i)*2>(18 if toe or fin else 85)*SC: stroke(q[i:j],ww[i:j])
c.restore(); edge(SK,OUT)
fill(SQ,'#15171d'); clip(SQ); sl=g(lum,9*SC); sn=np.dstack([g(np.where(shorts,nrm[...,k],0),26*SC) for k in range(3)]); sn/=np.maximum(np.linalg.norm(sn,axis=2,keepdims=True),1e-3); fill(cont(shorts&(sn@Ld<.20),9*SC,16*SC,int(14000*SC*SC),7*SC),'#0a0b0e'); fill(cont(np.isin(idx,[i for i,n in enumerate(low) if 'waistband' in n]),2*SC,4*SC,900),'#24272f'); c.restore(); edge(SQ,OUT*.9); bd=np.isin(idx,[i for i,n in enumerate(low) if 'waistband' in n]); clip(SQ); [edge(cont(bd,2*SC,6*SC,int(2000*SC*SC)),INN)]; c.restore()
# ---- eyes, then hair over them
if eye.any():
    E=cont(eye,.8,0,30,1.2); 
    for q in E: x,y=q.mean(0); R=46*SC; rg=cairo.RadialGradient(x,y,4,x,y,R); rg.add_color_stop_rgba(0,1,1,1,.5); rg.add_color_stop_rgba(1,1,1,1,0); clip(SK); c.arc(x,y,R,0,7); c.set_source(rg); c.fill(); c.restore()
    edge(E,2.6*SC); fill(E,'eye')
hm=holes(cv2.morphologyEx(hair.astype(np.uint8),cv2.MORPH_OPEN,el(1.5))>0,int(2600*SC*SC)); HQ=[tips(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),3.6*SC,True)[:,0].astype(float),26*SC,7*SC) for q in cont(hm,.8,0,int(900*SC*SC))]
paint(HQ,hair); clip(HQ); c.push_group(); hl=g(np.where(hair,lum,0),2*SC)/np.maximum(g(hair,2*SC),1e-3); fill(cont((hl>31)&hair,1.6*SC,2*SC,int(500*SC*SC),1.5*SC),'hair3'); c.pop_group_to_source(); c.paint_with_alpha(.2); c.restore(); edge(HQ,MED*.95,0)
S.flush(); im=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3]; cv2.imwrite(out,im); print(out,'groups',len(labs),'borders',len(adj))
