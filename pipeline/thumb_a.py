import os; BASE=os.environ.get('BASE','rig/th')      # CUTOUT=1 saves just him, NOCUT=1 keeps the forearm closed
# forearm thumbnail, version A (blue, words together): python3 thumb_a.py out.png     (needs rig/th_*.png from shoot, light, anime_ink, skin_tone)
import cv2,json,sys,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; OX,OY=[int(v) for v in (sys.argv[2] if len(sys.argv)>2 else '-105,90').split(',')]
S=cv2.imread(BASE+'f_s.png').astype(np.float32); d=cv2.imread(BASE+'_id.png').astype(int); ids=json.load(open(BASE+'_ids.json')); P=json.load(open(BASE+'_pts.json')); hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
idx=np.round((d[...,2]-4)/8).astype(int)+32*np.round((d[...,1]-4)/8).astype(int)+1024*np.round((np.maximum(d[...,0],4)-4)/8).astype(int); idx[d.sum(2)<8]=0; hh,ww=idx.shape; L=S@np.array([.114,.587,.299],np.float32); rng=np.random.RandomState(4)
# ---- cut him out cleanly
fg=idx>0; sat=S.max(2)-S.min(2); eye=idx==ids.index('EyeL')+1; ink=np.clip(1-L/226,0,1); al=np.where(fg&~((L>185)&(S[...,0]>S[...,2]-4)&~cv2.dilate(eye.astype(np.uint8),np.ones((9,9))).astype(bool)),1,ink); al=np.where((sat>38)&(S[...,2]>S[...,0]),1,al).astype(np.float32); al*=cv2.dilate(fg.astype(np.uint8),np.ones((15,15)))
col=np.where((al<1)[...,None],hx('#0d0a0a'),S); hot=np.clip((L-208)/30,0,1)*(~cv2.dilate(eye.astype(np.uint8),np.ones((5,5))).astype(bool)); col=col*(1-hot[...,None])+hx('#f8d3b3')*hot[...,None]      # matte skin, no shine
ex,ey=[np.where(eye)[k] for k in(1,0)]; mid=(ex.min()+ex.max())/2; q=ex<mid; cx,cy=ex[q].mean(),ey[q].mean()                                                     # the far eye is foreshortened into a blob: redraw it as the same sharp shape
ov=np.zeros((hh,ww),np.uint8); cv2.ellipse(ov,(int(cx),int(cy)),(25,21),0,0,360,1,-1); rg=(cv2.dilate(ov,np.ones((15,15)))>0)&(ov==0)&(L>130)&(L<225)&~eye; ow=g(ov,2.2)[...,None]*(sat>0)[...,None]; ow*=(~np.isin(idx,[ids.index('Hair')+1]))[...,None]; col=col*(1-ow)+np.median(S[rg],0)*ow
def eyeshape(pts,f_): m_=np.zeros((hh*4,ww*4),np.uint8) if 0 else None; b_=np.zeros((240,320),np.uint8); cv2.fillPoly(b_,[np.round((np.array(pts,float)+[40,30])*4*1.0).astype(np.int32)],255,cv2.LINE_AA); b_=cv2.resize(b_,(80,60),interpolation=cv2.INTER_AREA).astype(np.float32)/255; x_,y_=int(cx)-40,int(cy)-30; w_=b_[...,None]*(~np.isin(idx,[ids.index('Hair')+1]))[y_:y_+60,x_:x_+80,None]; col[y_:y_+60,x_:x_+80]=col[y_:y_+60,x_:x_+80]*(1-w_)+hx(f_)*w_
eyeshape([(-21,-16),(-8,-10),(8,-2),(21,8),(18,11),(2,11),(-12,7),(-19,-3)],'#2a1210'); eyeshape([(-18,-12),(-7,-7),(8,1),(17,8),(2,9),(-11,5),(-16,-3)],'#ffffff')
# ---- FLATSKIN=1: skin in three flat tones with clean edges; ink, hair, eyes and nail stay
if os.environ.get('FLATSKIN'):
    ih_=idx==ids.index('Hair')+1; Lc=col@np.array([.114,.587,.299],np.float32); xx0=np.mgrid[0:hh,0:ww][1]; farE=eye&(xx0<mid); nearE=eye&(xx0>=mid); sk=(fg|(al>.5))&~ih_&~cv2.dilate(nearE.astype(np.uint8),np.ones((3,3))).astype(bool); hole=cv2.dilate((eye|(ov>0)).astype(np.uint8),np.ones((13,13)))>0
    core=((Lc<34)&(al>.3)).astype(np.uint8); nr=cv2.dilate(core,cv2.getStructuringElement(2,(7,7)))>0; ok_=(sk&~nr&(al>.9)&~hole).astype(np.float32); nb=lambda s_:g(Lc*ok_,s_)/np.maximum(g(ok_,s_),1e-3)
    big_=nb(9.); fst=np.clip(g((np.mgrid[0:hh,0:ww][1]<560).astype(np.float32),25),0,1); fld=np.where(g(ok_,9.)>.02,big_*(1-fst)+nb(3.2)*fst,nb(30.))
    def clean(m,mn):                                                # drop specks and pinholes, then round the edge
        m=m.astype(np.uint8)
        for v_ in(1,0):
            n_,lb,st_,_=cv2.connectedComponentsWithStats((m==v_).astype(np.uint8)*sk.astype(np.uint8),connectivity=4)
            for q_ in range(1,n_):
                if st_[q_,4]<mn: m[lb==q_]=1-v_
        return np.clip((g(m,4.0)-.5)/.16+.5,0,1)[...,None]
    T1,T2=[float(q_) for q_ in os.environ.get('TONES','150,80').split(',')]; m1=clean(fld<T1,2600); yy_,xx_=np.mgrid[0:hh,0:ww].astype(np.float32); nk=np.exp(-(((xx_-1275)/150)**2+((yy_-615)/85)**2)**2); m2=clean((fld<T2+float(os.environ.get('NECK','-90'))*nk)&(nk>.02),1500)
    fl=hx('#f6caa6')*(1-m1)+hx('#d0906f')*m1; fl=fl*(1-m2)+hx('#93513f')*m2
    lum1=fl@np.array([.114,.587,.299],np.float32); ia=np.where(nr&~((ov>0)|farE),np.clip((np.maximum(fld,60)-Lc)/(np.maximum(fld,60)-12),0,1),0); ia=np.where(core>0,np.where((ov>0)|farE,0,np.maximum(ia,np.clip((40-Lc)/22,0,1))),ia)[...,None]
    new=fl*(1-ia)+hx('#120907')*ia; nl=np.zeros((hh,ww),np.uint8); cv2.fillPoly(nl,[np.round(np.array([(352,60),(376,58),(404,68),(426,88),(424,101),(402,98),(374,88),(354,78)])/1.6+[110,180]).astype(np.int32)],1); keep_=g(cv2.dilate(nl,np.ones((5,5))),1.2)[...,None]
    FS=float(os.environ['FLATSKIN']); w_=(sk.astype(np.float32))[...,None]*(1-keep_)*np.maximum(FS,g(hole&(xx0<mid),5))[...,None]; col=col*(1-w_)+new*w_; SOFT=.38*(1-float(os.environ['FLATSKIN']))
    eyeshape([(-21,-16),(-8,-10),(8,-2),(21,8),(18,11),(2,11),(-12,7),(-19,-3)],'#120907'); eyeshape([(-18,-12),(-7,-7),(8,1),(17,8),(2,9),(-11,5),(-16,-3)],'#ffffff')
else: SOFT=.38
# ---- open forearm
KEY=('carpi','brachiorad','digitorum','pronator','palmaris','pollicis','digiti minimi','supinator'); fa=[i+1 for i,n in enumerate(ids) if 'eft' in n and 'foot' not in n and any(k in n.lower() for k in KEY)]
M=np.isin(idx,fa)|(idx==ids.index('HandMergedL')+1); M=g(M,5)>.5; e,w=np.array(P['Llo']),np.array(P['Lhand']); ax=(w-e)/np.linalg.norm(w-e); nx=np.array([-ax[1],ax[0]]); Y,X=np.mgrid[0:hh,0:ww].astype(np.float32); s=((X-e[0])*ax[0]+(Y-e[1])*ax[1])/np.linalg.norm(w-e); r=(X-e[0])*nx[0]+(Y-e[1])*nx[1]
bins=np.linspace(-.1,1.1,61); lo,hi=[],[]
for a,b in zip(bins,bins[1:]): q=r[M&(s>=a)&(s<b)]; lo.append(np.percentile(q,1) if len(q)>30 else np.nan); hi.append(np.percentile(q,99) if len(q)>30 else np.nan)
c=(bins[1:]+bins[:-1])/2; ok=~np.isnan(lo); sm=lambda v:np.convolve(np.pad(np.interp(c,c[ok],np.array(v)[ok]),4,mode='edge'),np.ones(9)/9,'valid'); lo,hi=np.interp(s,c,sm(lo)),np.interp(s,c,sm(hi)); u=(r-lo)/np.maximum(hi-lo,1)            # 0..1 across, s along
t=np.linspace(0,1,400); wob=lambda k,a:np.interp(np.clip(u,0,1),t,a*np.convolve(rng.randn(400+k),np.ones(k)/k,'valid')[:400]*np.sqrt(k))
s0=.03+wob(40,.012)+.10*np.abs(u-.45); s1=1.0-wob(40,.010)-.10*np.abs(u-.5); ew=np.interp(s,np.linspace(-.1,1.1,300),np.convolve(rng.randn(308),np.ones(9)/9,'valid')*.02); win=M&(s>s0)&(s<s1)&(u>.07+ew)&(u<.93+ew); win=g(win,6)>.5
if os.environ.get('NOCUT'): win[:]=False
bump=np.zeros((hh,ww),np.float32); cuts=[0,.20,.37,.56,.74,1.]; uu=np.clip((u-.02)+.10*np.sin(s*3.2+.4)*(1-u)*u*2.2,0,.999)                                      # five long muscles, slightly S-shaped
k=np.digitize(uu,cuts)-1; ca,cb=np.array(cuts)[np.clip(k,0,4)],np.array(cuts)[np.clip(k,0,4)+1]; v=(uu-ca)/(cb-ca)*2-1; body=np.sqrt(np.clip(1-v*v,0,1))
fib=np.zeros((hh,ww),np.float32); N=rng.randn(520,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=2.2,sigmaY=1.1); N/=N.std(); fib=cv2.remap(N,(np.clip(s,0,1)*58).astype(np.float32),(np.clip(uu,0,1)*518).astype(np.float32),cv2.INTER_CUBIC)
form=np.clip((g(np.where(M,L,0),14)/np.maximum(g(M,14),1e-3)-95)/110,0,1); val=.20+.42*form+.36*(body-.45)-.16*np.clip(v,-1,1)+.055*fib; R_=[(0,'#2a0508'),(.18,'#5c0c12'),(.42,'#a31a1e'),(.66,'#d8332c'),(.86,'#f0664e'),(1.,'#ffa184')]
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); red=ramp(R_,np.clip(val,0,1)); ts=.70+.07*np.cos(k*2.1)+.13*(1-body)*0+.16*np.abs(v)**1.6; ten=np.clip((s-ts+.035*fib)/.07,0,1)*np.clip((body-.30)/.25,0,1)*.92; pale=ramp([(0,'#5a2a26'),(.35,'#b07a68'),(.7,'#e6c3aa'),(1,'#f8e4d0')],np.clip(val+.10,0,1)); red=red*(1-ten[...,None])+pale*ten[...,None]
gap=np.clip((np.abs(v)-.93)/.05,0,1)*(k>=0); red=red*(1-gap[...,None]*.85)+hx('#1c0406')*gap[...,None]*.85
di=cv2.distanceTransform(win.astype(np.uint8),2,5); do=cv2.distanceTransform((~win).astype(np.uint8),2,5); red*=np.clip(.35+di/26,0,1)[...,None]                 # the skin casts a shadow onto the muscle
A=lambda x:np.clip(x,0,1)[...,None]; inM=g(M,1.5); far=np.clip((7.5-do)/1.4,0,1)*inM; cut_=hx('#c9805f')*(1-A(form*1.3))+hx('#ffd3b0')*A(form*1.3); o=col*(1-A(np.clip(1-(do-7)/16,0,1)*inM*SOFT))                 # a thin lit edge of skin, soft shade behind it, no sticker outline
o=o*(1-A(far))+cut_*A(far); wa=A(g(win,.9)); o=o*(1-wa)+red*wa; lin=A(3.2-np.minimum(di,99)/1.2)*A(win.astype(float)); o=o*(1-lin)+hx('#170304')*lin; col=o
pd=max(0,-OX); col=np.pad(col,((0,0),(pd,0),(0,0))); al=np.pad(al,((0,0),(pd,0))); PX=OX; OX=max(OX,0)
C=col[OY:OY+H,OX:OX+W]; AL=al[OY:OY+H,OX:OX+W]; Yk,Xk=np.mgrid[0:H,0:W].astype(np.float32)
# ---- the hall and the solid words come from rig/thumb_scene.py, shot through the same camera
rd=lambda n:cv2.resize(cv2.imread('rig/ts_%s.png'%n,-1),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); b0=rd('bg')[...,:3]
hd=np.array(P['head'])-[PX,OY]; V=(hd[0],hd[1]+120); rad=np.hypot((Xk-V[0])/1.35,Yk-V[1])
soft=g(b0,4.5).mean(2); tone=np.clip(soft/235,0,1)**.62; bg=ramp([(0,'#10264d'),(.22,'#1a3d75'),(.45,'#2f66ad'),(.75,'#7fb4ea'),(1,'#dcefff')],tone)                     # one blue family, softly out of focus
hot=np.clip(b0-150,0,255).mean(2,keepdims=True)*np.array([1.,.86,.66],np.float32); bg+=g(hot,30)*.35+g(hot,90)*.6; gl=np.exp(-(rad/560)**2)[...,None]; bg=bg*(1-.55*gl)+hx('#5b97db')*.55*gl      # light gathers behind him
def put(n,ed):
    global bg
    w_=rd(n); a_=w_[...,3]/255; w_=w_[...,:3]/np.maximum(a_,.02)[...,None]*1.; sh=g(np.roll(a_,(22,14),(0,1)),20)[...,None]; bg=bg*(1-.72*sh)
    ol=cv2.dilate(a_,cv2.getStructuringElement(2,(2*ed+1,)*2)); ol=g(ol,.8)[...,None]; bg=bg*(1-ol)+hx('#081633')*ol                                       # same ink outline as him
    bg=bg*(1-a_[...,None])+np.clip(np.where(w_.min(2,keepdims=True)>120,w_*1.10+6,w_),0,255)*a_[...,None]
TX=os.environ.get('TXT','top'); LN=[("WON'T GROW",1370,112,1130)] if TX=='top' else [("THIS WON'T",62,800,640),("GROW",62,945,640)]      # flat words: text, x (centre or left), middle height, max width
import glob; FT=os.environ.get('FONT') or [l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Poppins-ExtraBoldItalic' in l or 'Poppins-BoldItalic' in l][0]
tm=Image.new('L',(W*2,H*2)); td=ImageDraw.Draw(tm); fz=int(os.environ.get('FZ','118'))*2; f_=ImageFont.truetype(FT,fz); COL=os.environ.get('COL','#ffffff')
for s_,x_,y_,mw in LN: bb=f_.getbbox(s_); td.text((x_*2-((bb[0]+bb[2])/2 if TX=='top' else bb[0]),y_*2-(bb[1]+bb[3])/2),s_,255,font=f_)
tm=np.array(tm.resize((W,H),Image.LANCZOS)).astype(np.float32)[...,None]/255; q_=g(cv2.dilate(tm[...,0],np.ones((41,41))),34)[...,None]; calm=ramp([(0,'#17376b'),(1,'#1f4c8c')],np.clip(Xk/W,0,1)); q_=np.maximum(q_,g((Yk<205)&(Xk>700),26)[...,None]) if TX=='top' else q_; q_=np.clip(q_*1.25,0,1); bg=bg*(1-q_)+calm*q_      # lamps fade out behind the words
# ---- put him in front, lit from the same place
near=np.interp(Xk+.35*(Yk-600),[850,1500],[1.0,1.0 if os.environ.get('BG') else .88])[...,None]; C=C*near; ih=(idx==ids.index('Hair')+1); ih=np.pad(ih,((0,0),(pd,0)))[OY:OY+H,OX:OX+W]
er=cv2.erode(AL,cv2.getStructuringElement(2,(17,17))); inn=np.where(ih,g(AL,1.),g(er,1.)); up=np.clip(inn-g(np.roll(inn,(5,-6),(0,1)),1.5),0,1)*(0 if os.environ.get('BG') else 1)*np.clip((Xk-1230)/160,0,1)*np.where(ih,.34,.50)*(np.where(ih,1,C.mean(2)>70)); C=C*(1-up[...,None])+hx('#dfe8f2')*up[...,None]      # thin light from the lamps, inside his ink line
def lock(p,c_='#060608'):                                        # a strand of hair with clean edges, in picture coordinates
    m_=np.zeros((H*4,W*4),np.uint8); cv2.fillPoly(m_,[np.round(np.array(p,float)*4).astype(np.int32)],255); m_=cv2.resize(m_,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.; C[:]=C*(1-m_)+hx(c_)*m_
if 'hl_old' in os.environ: lock([(1366,306),(1440,300),(1428,322),(1421,340),(1419,362),(1418,390),(1414,418),(1405,398),(1396,372),(1388,350),(1378,330)])      # the loose strand over his eye now grows out of the fringe
if os.environ.get('CUTOUT'): cv2.imwrite(sys.argv[1],np.dstack([np.clip(C,0,255),AL*255]).astype(np.uint8)); raise SystemExit
FB=os.environ.get('BG','')                                      # BG='#6aa5ea' = one flat colour: no hall, glow, shadow or vignette
halo=g(AL,22)[...,None]*(1-AL[...,None]); bg=bg*(1-.30*halo); a=AL[...,None]; out=bg*(1-a)+C*a
if FB: out=np.ones_like(bg)*hx(FB)*(1-a)+C*a
FLAT=(tm*(1-AL[...,None]))
if not FB: out*=np.clip(1.06-.30*(np.hypot((Xk-W/2)/W*1.5,(Yk-H/2)/H*1.3))**2.2,0,1.05)[...,None]
out=out*(1-FLAT)+hx(COL)*FLAT; out=np.clip(out,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[1],out); sml=cv2.resize(out,(336,189),interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[1].replace('.png','_phone.png'),sml)
