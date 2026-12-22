import cv2,numpy as np,cairocffi as cairo,sys,os
src,out=sys.argv[1],sys.argv[2]; y0,y1,x0,x1=map(int,sys.argv[3:7]); sc=float(sys.argv[7]); px,py=int(sys.argv[8]),int(sys.argv[9])
S=float(sys.argv[10]); tx1,ty1,tx2,ty2=map(int,sys.argv[11:15])
W,H=1280,720; BG=(250,236,214)
img=cv2.imread(src); _ai=cv2.imread(os.environ['ALPHASRC']) if os.environ.get('ALPHASRC') else img; bgc=_ai[3,3].astype(int)
d=np.abs(_ai.astype(int)-bgc).sum(2); a=np.clip((d-12)/30.0,0,1).astype(np.float32)
nb=(d<=42).astype(np.uint8); n_,lb=cv2.connectedComponents(nb); edge=set(np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]).tolist())-{0}
sz=np.bincount(lb.ravel()); outside=np.isin(lb,list(edge))|((sz[lb]>1500)&(lb>0)); a[~outside]=1
cut=cv2.resize(img[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); al=cv2.resize(a[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
# background + text (text BEHIND the character)
import os,math
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
FX,FY=float(os.environ.get('FX','620')),float(os.environ.get('FY','300'))
# vertical gradient: soft sky blue top -> paler bottom
t=(yy/H)[...,None]

BGP={'blue':dict(a=[112,64,20],b=[132,82,30],glow=[200,150,90],vig=[45,22,6],fl=[215,170,120],dot=[60,30,8]),
     'teal':dict(a=[70,52,8],b=[86,64,12],glow=[205,170,45],vig=[26,16,2],fl=[220,200,120],dot=[40,28,4]),
     'navyteal':dict(a=[58,32,6],b=[74,44,10],glow=[200,150,40],vig=[22,10,2],fl=[220,190,120],dot=[34,18,4]),
     'purple':dict(a=[66,18,40],b=[82,26,52],glow=[205,95,150],vig=[26,6,14],fl=[220,150,200],dot=[40,10,22]),
     'emerald':dict(a=[40,52,8],b=[52,66,12],glow=[120,190,60],vig=[12,18,2],fl=[160,220,140],dot=[18,26,4]),
     'charcoal_darker':dict(a=[33,32,31],b=[41,40,39],glow=[88,86,84],vig=[12,12,12],fl=[150,148,146],dot=[12,12,12]),
     'charcoal_dark':dict(a=[45,44,43],b=[55,54,53],glow=[104,102,100],vig=[18,18,18],fl=[150,148,146],dot=[16,16,16]),
     'charcoal':dict(a=[54,53,52],b=[64,63,62],glow=[112,110,108],vig=[24,24,24],fl=[150,148,146],dot=[20,20,20])}[os.environ.get('BG','blue')]
g=np.array(BGP['a'],np.float32)*(1-t)+np.array(BGP['b'],np.float32)*t
# radial glow behind character
r=np.sqrt(((xx-FX)/W)**2+((yy-FY)/H*0.8)**2)
glow=np.exp(-(r/0.32)**2)[...,None]; g=g*(1-0.7*glow)+np.array(BGP['glow'],np.float32)*0.7*glow
# edge vignette in deeper blue
v=np.clip((r-0.35)/0.55,0,1)[...,None]**1.5; g=g*(1-0.6*v)+np.array(BGP['vig'],np.float32)*0.6*v
# manga focus lines
fl=np.zeros((H,W),np.uint8); rng=np.random.RandomState(3)
for k in range(150):
    ang=rng.uniform(0,2*math.pi); r0=rng.uniform(330,430); r1=1500
    w=rng.uniform(1.5,6)
    a0=ang-w/r1*0.5; a1=ang+w/r1*0.5
    p=np.array([[FX+r0*math.cos(ang),FY+r0*math.sin(ang)],[FX+r1*math.cos(a0),FY+r1*math.sin(a0)],[FX+r1*math.cos(a1),FY+r1*math.sin(a1)]],np.int32)
    p2=np.array([[FX+r0*math.cos(ang),FY+r0*math.sin(ang)],[FX+r1*math.cos(ang-w*3/r1),FY+r1*math.sin(ang-w*3/r1)],[FX+r1*math.cos(ang+w*3/r1),FY+r1*math.sin(ang+w*3/r1)]],np.int32)
    cv2.fillPoly(fl,[p2],255,cv2.LINE_AA)
flf=fl.astype(np.float32)/255*np.clip((r-0.25)/0.3,0,1)
flf=flf*float(os.environ.get('FLINES','1'))
g=g*(1-0.22*flf[...,None])+np.array(BGP['fl'],np.float32)*0.22*flf[...,None]
# halftone dots in the corners
hd=np.zeros((H,W),np.float32); step=18
for cy in range(0,H+step,step):
    for cx in range(0,W+step,step):
        off=(step/2 if (cy//step)%2 else 0)
        rr=np.sqrt(((cx+off-FX)/W)**2+((cy-FY)/H*0.8)**2)
        rad=np.clip((rr-0.42)/0.35,0,1)*step*0.42
        if rad>0.6: cv2.circle(hd,(int(cx+off),cy),int(round(rad)),1.0,-1,cv2.LINE_AA)
g=g*(1-0.2*hd[...,None])+np.array(BGP['dot'],np.float32)*0.2*hd[...,None]
RG=float(os.environ.get('RGLOW','0'))
if RG>0:
    A0=np.zeros((H,W),np.float32); h0,w0=al.shape; ya0,yb0=max(0,py),min(H,py+h0); xa0,xb0=max(0,px),min(W,px+w0)
    A0[ya0:yb0,xa0:xb0]=al[ya0-py:yb0-py,xa0-px:xb0-px]
    Ab=(A0>0.5).astype(np.uint8)
    ff=Ab.copy(); m_=np.zeros((H+2,W+2),np.uint8)
    for sx_,sy_ in ((0,0),(W-1,0)): 
        if ff[sy_,sx_]==0: cv2.floodFill(ff,m_,(sx_,sy_),2)
    filled=(ff!=2).astype(np.float32)
    Abf=Ab.astype(np.float32)
    g1=cv2.GaussianBlur(Abf,(0,0),8); g2=cv2.GaussianBlur(Abf,(0,0),28); g3=cv2.GaussianBlur(Abf,(0,0),65)
    gl=np.clip(g1*0.9+g2*0.8+g3*0.55,0,1)*RG*(1-filled)
    red=np.array([28,22,235],np.float32)
    g=g*(1-gl[...,None])+red*gl[...,None]
bgimg=np.clip(g,0,255).astype(np.uint8)
bg=np.dstack([bgimg,np.full((H,W),255,np.uint8)])

FONT=os.environ.get('FONT','Anton'); SLANT=float(os.environ.get('SLANT','0')); SHX=float(os.environ.get('SHX','9')); SHY=float(os.environ.get('SHY','11')); SHA=float(os.environ.get('SHA','0.22'))
def setfont(c):
    c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if os.environ.get('BOLD') else cairo.FONT_WEIGHT_NORMAL)
def _fs(c):
    c.set_font_size(S)
    if SLANT: c.set_font_matrix(cairo.Matrix(S,0,-SLANT*S,S,0,0))
buf=bytearray(np.ascontiguousarray(bg).tobytes()); s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); setfont(c)
def word(t,x,y,fill=(1,1,1),lw=None):
    lw=float(os.environ.get('OLW','0.14')) if lw is None else lw
    _fs(c); c.move_to(x+SHX,y+SHY); c.text_path(t); c.set_source_rgba(*[float(v) for v in os.environ.get('SHC','0,0,0').split(',')],SHA); c.set_line_width(S*lw); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if 'SHA' in os.environ: c.stroke_preserve()
    c.fill()
    c.move_to(x,y); c.text_path(t); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(0,0,0); c.set_line_width(S*lw); c.stroke_preserve()
    G=os.environ.get('GRAD')
    if G and fill==(1,1,1):
        x0_,y0_,w_,h_=c.text_extents(t)[:4]; gr=cairo.LinearGradient(0,y+y0_,0,y+y0_+h_); g2=tuple(float(v) for v in G.split(','))
        gr.add_color_stop_rgb(0,1,1,1); gr.add_color_stop_rgb(0.55,1,1,1); gr.add_color_stop_rgb(1,*g2); c.set_source(gr)
    else: c.set_source_rgb(*fill)
    c.fill()
_fs(c); e2=c.text_extents("grow."); e1=c.text_extents("won't")
if os.environ.get('FITW'):
    S=S*float(os.environ['FITW'])/e1[2]; _fs(c); e2=c.text_extents("grow."); e1=c.text_extents("won't")
M=os.environ.get('MARGIN')
if M:
    M=float(M); lwv=S*float(os.environ.get('OLW','0.14'))/2; XO=int(os.environ.get('XOFF','0')); tx1=int(M+lwv-e1[0])-XO; tx2=int(W-M-lwv-e2[2]-e2[0])-XO
if tx2<0: tx2=int(W+tx2-e2[2]-e2[0])
if os.environ.get('STACK'):
    M_=float(os.environ.get('MARGIN','60')); lwv=S*float(os.environ.get('OLW','0.14'))/2
    tx1=int(M_+lwv-e1[0]); tx2=int(M_+lwv-e2[0])+int(os.environ.get('STACKX2','0')); ty2=int(ty1+S*float(os.environ.get('LINEH','1.0')))
if not os.environ.get('TEXTFRONT'): word("won't",tx1,ty1)
if not os.environ.get('FRONT2') and not os.environ.get('TEXTFRONT'): word("grow.",tx2,ty2,tuple(float(v) for v in os.environ.get("GROWCOL","1,1,1").split(",")),float(os.environ.get("OLW2",os.environ.get("OLW","0.14"))))
s.flush()
base=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR).astype(np.float32)
A=np.zeros((H,W),np.float32); C=np.zeros((H,W,3),np.float32)
h_,w_=al.shape; ya,yb=max(0,py),min(H,py+h_); xa,xb=max(0,px),min(W,px+w_)
A[ya:yb,xa:xb]=al[ya-py:yb-py,xa-px:xb-px]; C[ya:yb,xa:xb]=cut[ya-py:yb-py,xa-px:xb-px]
sh=cv2.GaussianBlur(A,(0,0),14); sh=cv2.warpAffine(sh,np.float32([[1,0,10],[0,1,12]]),(W,H)); base=base*(1-0.35*sh[...,None])
res=np.clip(base*(1-A[...,None])+C*A[...,None],0,255).astype(np.uint8)
if os.environ.get('FRONT2') or os.environ.get('TEXTFRONT'):
    rb=np.ascontiguousarray(cv2.cvtColor(res,cv2.COLOR_BGR2BGRA)); b2=bytearray(rb.tobytes()); s=cairo.ImageSurface.create_for_data(b2,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); setfont(c)
    if os.environ.get('TEXTFRONT'): word("won't",tx1,ty1)
    word("grow.",tx2,ty2,tuple(float(v) for v in os.environ.get("GROWCOL","1,1,1").split(",")),float(os.environ.get("OLW2",os.environ.get("OLW","0.14")))); s.flush(); res=cv2.cvtColor(np.frombuffer(bytes(b2),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)
cv2.imwrite(out,res); cv2.imwrite(out.replace('.png','_phone.png'),cv2.resize(res,(320,180),interpolation=cv2.INTER_AREA))
