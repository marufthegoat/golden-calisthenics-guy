# forearm thumbnail: python3 thumb_forearm.py out.png     (needs rig/th_*.png from shoot, light, anime_ink, skin_tone)
import cv2,json,sys,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; OX,OY=[int(v) for v in (sys.argv[2] if len(sys.argv)>2 else '-105,90').split(',')]
S=cv2.imread('rig/th_s.png').astype(np.float32); d=cv2.imread('rig/th_id.png').astype(int); ids=json.load(open('rig/th_ids.json')); P=json.load(open('rig/th_pts.json')); hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
idx=np.round((d[...,2]-4)/8).astype(int)+32*np.round((d[...,1]-4)/8).astype(int)+1024*np.round((np.maximum(d[...,0],4)-4)/8).astype(int); idx[d.sum(2)<8]=0; hh,ww=idx.shape; L=S@np.array([.114,.587,.299],np.float32); rng=np.random.RandomState(4)
# ---- cut him out cleanly
fg=idx>0; sat=S.max(2)-S.min(2); eye=idx==ids.index('EyeL')+1; ink=np.clip(1-L/226,0,1); al=np.where(fg&~((L>185)&(S[...,0]>S[...,2]-4)&~cv2.dilate(eye.astype(np.uint8),np.ones((9,9))).astype(bool)),1,ink); al=np.where((sat>38)&(S[...,2]>S[...,0]),1,al).astype(np.float32); al*=cv2.dilate(fg.astype(np.uint8),np.ones((15,15)))
col=np.where((al<1)[...,None],hx('#0d0a0a'),S); hot=np.clip((L-208)/30,0,1)*(~cv2.dilate(eye.astype(np.uint8),np.ones((5,5))).astype(bool)); col=col*(1-hot[...,None])+hx('#f8d3b3')*hot[...,None]      # matte skin, no shine
ex,ey=[np.where(eye)[k] for k in(1,0)]; mid=(ex.min()+ex.max())/2; q=ex<mid; cx,cy=ex[q].mean(),ey[q].mean()                                                     # the far eye is foreshortened into a blob: redraw it as the same sharp shape
ov=np.zeros((hh,ww),np.uint8); cv2.ellipse(ov,(int(cx),int(cy)),(25,21),0,0,360,1,-1); rg=(cv2.dilate(ov,np.ones((15,15)))>0)&(ov==0)&(L>130)&(L<225)&~eye; ow=g(ov,2.2)[...,None]*(sat>0)[...,None]; ow*=(~np.isin(idx,[ids.index('Hair')+1]))[...,None]; col=col*(1-ow)+np.median(S[rg],0)*ow
def eyeshape(pts,f_): m_=np.zeros((hh*4,ww*4),np.uint8) if 0 else None; b_=np.zeros((240,320),np.uint8); cv2.fillPoly(b_,[np.round((np.array(pts,float)+[40,30])*4*1.0).astype(np.int32)],255,cv2.LINE_AA); b_=cv2.resize(b_,(80,60),interpolation=cv2.INTER_AREA).astype(np.float32)/255; x_,y_=int(cx)-40,int(cy)-30; w_=b_[...,None]*(~np.isin(idx,[ids.index('Hair')+1]))[y_:y_+60,x_:x_+80,None]; col[y_:y_+60,x_:x_+80]=col[y_:y_+60,x_:x_+80]*(1-w_)+hx(f_)*w_
eyeshape([(-21,-16),(-8,-10),(8,-2),(21,8),(18,11),(2,11),(-12,7),(-19,-3)],'#2a1210'); eyeshape([(-18,-12),(-7,-7),(8,1),(17,8),(2,9),(-11,5),(-16,-3)],'#ffffff')
# ---- open forearm
KEY=('carpi','brachiorad','digitorum','pronator','palmaris','pollicis','digiti minimi','supinator'); fa=[i+1 for i,n in enumerate(ids) if 'eft' in n and 'foot' not in n and any(k in n.lower() for k in KEY)]
M=np.isin(idx,fa)|(idx==ids.index('HandMergedL')+1); M=g(M,5)>.5; e,w=np.array(P['Llo']),np.array(P['Lhand']); ax=(w-e)/np.linalg.norm(w-e); nx=np.array([-ax[1],ax[0]]); Y,X=np.mgrid[0:hh,0:ww].astype(np.float32); s=((X-e[0])*ax[0]+(Y-e[1])*ax[1])/np.linalg.norm(w-e); r=(X-e[0])*nx[0]+(Y-e[1])*nx[1]
bins=np.linspace(-.1,1.1,61); lo,hi=[],[]
for a,b in zip(bins,bins[1:]): q=r[M&(s>=a)&(s<b)]; lo.append(np.percentile(q,1) if len(q)>30 else np.nan); hi.append(np.percentile(q,99) if len(q)>30 else np.nan)
c=(bins[1:]+bins[:-1])/2; ok=~np.isnan(lo); sm=lambda v:np.convolve(np.pad(np.interp(c,c[ok],np.array(v)[ok]),4,mode='edge'),np.ones(9)/9,'valid'); lo,hi=np.interp(s,c,sm(lo)),np.interp(s,c,sm(hi)); u=(r-lo)/np.maximum(hi-lo,1)            # 0..1 across, s along
t=np.linspace(0,1,400); wob=lambda k,a:np.interp(np.clip(u,0,1),t,a*np.convolve(rng.randn(400+k),np.ones(k)/k,'valid')[:400]*np.sqrt(k))
s0=.03+wob(40,.012)+.10*np.abs(u-.45); s1=1.0-wob(40,.010)-.10*np.abs(u-.5); ew=np.interp(s,np.linspace(-.1,1.1,300),np.convolve(rng.randn(308),np.ones(9)/9,'valid')*.02); win=M&(s>s0)&(s<s1)&(u>.07+ew)&(u<.93+ew); win=g(win,6)>.5
bump=np.zeros((hh,ww),np.float32); cuts=[0,.20,.37,.56,.74,1.]; uu=np.clip((u-.02)+.10*np.sin(s*3.2+.4)*(1-u)*u*2.2,0,.999)                                      # five long muscles, slightly S-shaped
k=np.digitize(uu,cuts)-1; ca,cb=np.array(cuts)[np.clip(k,0,4)],np.array(cuts)[np.clip(k,0,4)+1]; v=(uu-ca)/(cb-ca)*2-1; body=np.sqrt(np.clip(1-v*v,0,1))
fib=np.zeros((hh,ww),np.float32); N=rng.randn(520,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=2.2,sigmaY=1.1); N/=N.std(); fib=cv2.remap(N,(np.clip(s,0,1)*58).astype(np.float32),(np.clip(uu,0,1)*518).astype(np.float32),cv2.INTER_CUBIC)
form=np.clip((g(np.where(M,L,0),14)/np.maximum(g(M,14),1e-3)-95)/110,0,1); val=.20+.42*form+.36*(body-.45)-.16*np.clip(v,-1,1)+.055*fib; R_=[(0,'#2a0508'),(.18,'#5c0c12'),(.42,'#a31a1e'),(.66,'#d8332c'),(.86,'#f0664e'),(1.,'#ffa184')]
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); red=ramp(R_,np.clip(val,0,1)); ts=.70+.07*np.cos(k*2.1)+.13*(1-body)*0+.16*np.abs(v)**1.6; ten=np.clip((s-ts+.035*fib)/.07,0,1)*np.clip((body-.30)/.25,0,1)*.92; pale=ramp([(0,'#5a2a26'),(.35,'#b07a68'),(.7,'#e6c3aa'),(1,'#f8e4d0')],np.clip(val+.10,0,1)); red=red*(1-ten[...,None])+pale*ten[...,None]
gap=np.clip((np.abs(v)-.93)/.05,0,1)*(k>=0); red=red*(1-gap[...,None]*.85)+hx('#1c0406')*gap[...,None]*.85
di=cv2.distanceTransform(win.astype(np.uint8),2,5); do=cv2.distanceTransform((~win).astype(np.uint8),2,5); red*=np.clip(.35+di/26,0,1)[...,None]                 # the skin casts a shadow onto the muscle
A=lambda x:np.clip(x,0,1)[...,None]; inM=g(M,1.5); far=np.clip((7.5-do)/1.4,0,1)*inM; cut_=hx('#c9805f')*(1-A(form*1.3))+hx('#ffd3b0')*A(form*1.3); o=col*(1-A(np.clip(1-(do-7)/16,0,1)*inM*.38))                 # a thin lit edge of skin, soft shade behind it, no sticker outline
o=o*(1-A(far))+cut_*A(far); wa=A(g(win,.9)); o=o*(1-wa)+red*wa; lin=A(3.2-np.minimum(di,99)/1.2)*A(win.astype(float)); o=o*(1-lin)+hx('#170304')*lin; col=o
pd=max(0,-OX); col=np.pad(col,((0,0),(pd,0),(0,0))); al=np.pad(al,((0,0),(pd,0))); PX=OX; OX=max(OX,0)
C=col[OY:OY+H,OX:OX+W]; AL=al[OY:OY+H,OX:OX+W]; Yk,Xk=np.mgrid[0:H,0:W].astype(np.float32)
# ---- room: charcoal, one soft light behind him, floor-to-ceiling lines that share his vanishing point
hd=np.array(P['head'])-[PX,OY]; V=(hd[0]-40,hd[1]-60); rad=np.hypot((Xk-V[0])/1.25,Yk-V[1]); bgk=np.exp(-(rad/560)**2)[...,None]; bg=hx('#17191d')*(1-bgk)+hx('#545a63')*bgk
an=np.arctan2(Yk-V[1],Xk-V[0]); ray=np.interp(an,np.linspace(-np.pi,np.pi,721),np.convolve(np.pad(rng.rand(721),2,mode='wrap'),np.ones(5)/5,'valid')); bg*=(1+.34*(ray-.5)*np.clip(rad/500,0,1))[...,None]
# ---- words on a wall in the same perspective
f=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Anton' in l][0]
def word(t_,h_):
    F=ImageFont.truetype(f,h_*2); b=F.getbbox(t_); I=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(I).text((-b[0],-b[1]),t_,font=F,fill=255); return np.array(I)
def put(t_,q_,c_,sp=0):
    I=word(t_,420); h_,w_=I.shape; m=cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32([[0,0],[w_,0],[w_,h_],[0,h_]]),np.float32(q_)),(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255; return m,hx(c_)
for t_,q_,c_ in(("WON'T",[(600,34),(1255,96),(1255,352),(600,412)],'#f3efe8'),('GROW',[(58,560),(905,716),(905,985),(58,1046)],'#d92f2a')):      # tall at the left, shrinking towards him: same vanishing point as the arm
    m,cc=put(t_,q_,c_); sh=g(np.roll(m,(12,10),(0,1)),10)[...,None]; bg=bg*(1-sh*.65); x0_,x1_=q_[0][0],q_[1][0]; shade=np.interp(Xk,[x0_,x1_],[1.0,.80])[...,None]; bg=bg*(1-m[...,None])+cc*shade*m[...,None]
# ---- put him in front, lit from the same place
near=np.interp(Xk+.35*(Yk-600),[850,1500],[1.0,.82])[...,None]; C=C*near; halo=g(AL,22)[...,None]*(1-AL[...,None]); bg=bg*(1-.45*halo); a=AL[...,None]; out=bg*(1-a)+C*a
out*=np.clip(1.06-.30*(np.hypot((Xk-W/2)/W*1.5,(Yk-H/2)/H*1.3))**2.2,0,1.05)[...,None]; out=np.clip(out,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[1],out); sml=cv2.resize(out,(336,189),interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[1].replace('.png','_phone.png'),sml)
