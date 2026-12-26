# close-up curl thumbnail: rig/cu_* + dumbbell + open forearm + words.  python3 thumb_b.py out.png
import cv2,sys,json,os,numpy as np,cairocffi as cairo
from scipy.interpolate import PchipInterpolator as PI
W,H=2240,1260; src=cv2.imread('rig/cu_s.png').astype(np.float32); ids=json.load(open('rig/cu_ids.json')); J=json.load(open('rig/cu_pts.json')); q=cv2.imread('rig/cu_id.png')[...,::-1].astype(int)//8; idx=q[...,0]|(q[...,1]<<5)|(q[...,2]<<10)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); rgb_=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5)); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s); INK='#120907'
bg0=np.array([232,227,219],np.float32); d0=np.abs(src-bg0).max(2); n,l,st,_=cv2.connectedComponentsWithStats((d0<4).astype(np.uint8),connectivity=4); bgm=np.isin(l,[i for i in range(1,n) if st[i,4]>900]); fg=~bgm
near1=cv2.dilate(bgm.astype(np.uint8),np.ones((5,5)))>0; lum=src.mean(2); al=np.where(near1,np.clip((bg0.mean()-lum)/(bg0.mean()-20),0,1),1.).astype(np.float32); al[bgm]=0; col=src.copy(); edge_=near1&fg; col[edge_&(al<.98)]=hx(INK)    # soft cut-out along his outline
sk=np.isin(idx,[i+1 for i,k in enumerate(ids) if not k.startswith(('Hair','Eye','Shorts','Waist'))])&(lum<246); cap=np.array([186,214,246],np.float32); col=np.where((sk&fg&~edge_)[...,None],np.minimum(col,cap),col)      # no bleached skin
def heal(cx,cy,a,b,rot):                                                        # smooth away a crease that reads as something else
    m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(cx,cy),(a,b),rot,0,360,255,-1); x0,x1,y0,y1=max(cx-260,0),min(cx+260,W),max(cy-260,0),min(cy+260,H); k=cv2.resize(col[y0:y1,x0:x1],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); f=cv2.inpaint(k,cv2.resize(m[y0:y1,x0:x1],(k.shape[1],k.shape[0]),interpolation=cv2.INTER_NEAREST),6,cv2.INPAINT_TELEA); f=g(cv2.resize(f,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC),6); w_=g(m[y0:y1,x0:x1]/255.,5)[...,None]; col[y0:y1,x0:x1]=col[y0:y1,x0:x1]*(1-w_)+f*w_
heal(1590,1048,46,86,28); heal(2076,908,80,92,20)
# ---- dumbbell: circles come straight from the 3D hand
Z=2; G=J['_grip']; sg=1 if J['_near']>0 else -1; PF,PN=[np.array(G[str(v*sg)]['60']) for v in(-50,50)]; m_f,m_n=PF.mean(0),PN.mean(0); mid=(m_f+m_n)/2; shape_=(PF-m_f)/60; AX=(m_n-m_f)/100
FL=float(os.environ.get('FLAT','.62')); C_=lambda d,r:mid+AX*d*FL+shape_*r*(1+.0022*d)*1.05                      # flattened perspective: the lens is too close for a true one
def canvas(): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*Z,H*Z); c=cairo.Context(s); c.scale(Z,Z); c.set_line_join(1); return s,c
def fin(s): s.flush(); a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H*Z,s.get_stride()//4,4)[:,:W*Z]; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); return a[...,:3],a[...,3]/255
def shp(c,P,f,lw=0,k=INK,a=1.): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.set_source_rgba(*rgb_(f),a); (c.fill_preserve() if lw else c.fill()); (c.set_source_rgb(*rgb_(k)),c.set_line_width(lw),c.stroke()) if lw else None
def disc(c,d1,d2,r,side,face,lite,dark,lw=9):                                   # a thick plate from d1 (far) to d2 (near the lens)
    a,b=C_(d1,r),C_(d2,r); h=cv2.convexHull(np.float32(np.vstack([a,b])))[:,0]; shp(c,h,side,lw); m=b.mean(0); shp(c,b,face,lw*.7)
    ins=m+(b-m)*.86; c.set_fill_rule(1); [ (c.move_to(*P[0]),[c.line_to(*p) for p in P[1:]],c.close_path()) for P in(b,ins)]; c.set_source_rgb(*rgb_(lite)); c.fill(); c.set_fill_rule(0)
    c.save(); c.move_to(*ins[0]); [c.line_to(*p) for p in ins[1:]]; c.close_path(); c.clip(); cr=ins+np.array([-.10,-.12])*np.ptp(b[:,0]); c.set_fill_rule(1); c.rectangle(0,0,W,H); c.move_to(*cr[0]); [c.line_to(*p) for p in cr[1:]]; c.close_path(); c.set_source_rgb(*rgb_(dark)); c.fill(); c.set_fill_rule(0); c.restore(); shp(c,ins,face,lw*.35,INK,0); return m
SIDE,FACE,LITE,DARK='#2c333e','#4a5564','#7d8ca0','#3a4350'
s,c=canvas(); disc(c,-120,-90,70,SIDE,FACE,LITE,DARK); disc(c,-90,-60,92,SIDE,FACE,LITE,DARK); h=cv2.convexHull(np.float32(np.vstack([C_(-60,14),C_(60,14)])))[:,0]; shp(c,h,'#aeb8c4',7); back=fin(s)
s,c=canvas(); disc(c,60,90,92,SIDE,FACE,LITE,DARK,11); disc(c,90,120,70,SIDE,FACE,LITE,DARK,10); disc(c,120,130,22,'#8793a3','#c2ccd6','#e6ecf1','#8f9bab',7); front=fin(s)
OUT=np.ones((H,W,3),np.float32)*hx('#a9d0f7')
if os.path.exists('muscle_b.py') and not os.environ.get('NOCUT'): exec(open('muscle_b.py').read())
over=lambda o,p,a:o*(1-a[...,None])+p*a[...,None]; pm=lambda o,r:o*(1-r[1][...,None])+r[0]
OUT=pm(OUT,back); OUT=over(OUT,col,al); OUT=pm(OUT,front)
X,Y=[int(v) for v in os.environ.get('CROP','176,168').split(',')]; o=OUT[Y:Y+1080,X:X+1920]
from PIL import Image,ImageDraw,ImageFont; import subprocess
FT=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Poppins-ExtraBoldItalic' in l or 'Poppins-BoldItalic' in l][0]
tm=Image.new('L',(3840,2160)); td=ImageDraw.Draw(tm); f_=ImageFont.truetype(FT,int(os.environ.get('FZ','138'))*2)
for t_,x_,y_ in(("WON'T",70,812),("GROW",70,950)): td.text((x_*2,y_*2),t_,font=f_,fill=255,anchor='lm')
tm=np.asarray(tm.resize((1920,1080),Image.LANCZOS)).astype(np.float32)/255; o=o*(1-tm[...,None])+hx('#101418')*tm[...,None]
cv2.imwrite(sys.argv[1],np.clip(o+.5,0,255).astype(np.uint8))
