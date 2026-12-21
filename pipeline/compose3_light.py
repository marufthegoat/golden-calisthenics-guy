import cv2,numpy as np,cairocffi as cairo,sys
src,out=sys.argv[1],sys.argv[2]; y0,y1,x0,x1=map(int,sys.argv[3:7]); sc=float(sys.argv[7]); px,py=int(sys.argv[8]),int(sys.argv[9])
S=float(sys.argv[10]); tx1,ty1,tx2,ty2=map(int,sys.argv[11:15])
W,H=1280,720; BG=(250,236,214)
img=cv2.imread(src); bgc=img[3,3].astype(int)
d=np.abs(img.astype(int)-bgc).sum(2); a=np.clip((d-12)/30.0,0,1).astype(np.float32)
nb=(d<=42).astype(np.uint8); n_,lb=cv2.connectedComponents(nb); edge=set(np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]).tolist())-{0}
sz=np.bincount(lb.ravel()); outside=np.isin(lb,list(edge))|((sz[lb]>1500)&(lb>0)); a[~outside]=1
cut=cv2.resize(img[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); al=cv2.resize(a[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
# background + text (text BEHIND the character)
import os,math
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
FX,FY=float(os.environ.get('FX','620')),float(os.environ.get('FY','300'))
# vertical gradient: soft sky blue top -> paler bottom
t=(yy/H)[...,None]
g=np.array([248,224,186],np.float32)*(1-t)+np.array([252,240,222],np.float32)*t
# radial glow behind character
r=np.sqrt(((xx-FX)/W)**2+((yy-FY)/H*0.8)**2)
glow=np.exp(-(r/0.32)**2)[...,None]; g=g*(1-0.85*glow)+np.array([255,253,248],np.float32)*0.85*glow
# edge vignette in deeper blue
v=np.clip((r-0.35)/0.55,0,1)[...,None]**1.5; g=g*(1-0.45*v)+np.array([214,168,110],np.float32)*0.45*v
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
g=g*(1-0.16*flf[...,None])+np.array([200,150,90],np.float32)*0.16*flf[...,None]
# halftone dots in the corners
hd=np.zeros((H,W),np.float32); step=18
for cy in range(0,H+step,step):
    for cx in range(0,W+step,step):
        off=(step/2 if (cy//step)%2 else 0)
        rr=np.sqrt(((cx+off-FX)/W)**2+((cy-FY)/H*0.8)**2)
        rad=np.clip((rr-0.42)/0.35,0,1)*step*0.42
        if rad>0.6: cv2.circle(hd,(int(cx+off),cy),int(round(rad)),1.0,-1,cv2.LINE_AA)
g=g*(1-0.12*hd[...,None])+np.array([180,120,60],np.float32)*0.12*hd[...,None]
bgimg=np.clip(g,0,255).astype(np.uint8)
bg=np.dstack([bgimg,np.full((H,W),255,np.uint8)])
buf=bytearray(np.ascontiguousarray(bg).tobytes()); s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.select_font_face('Anton')
def word(t,x,y):
    c.set_font_size(S); c.move_to(x+9,y+11); c.text_path(t); c.set_source_rgba(0,0,0,0.22); c.fill()
    c.move_to(x,y); c.text_path(t); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(0,0,0); c.set_line_width(S*0.14); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill()
c.set_font_size(S); e2=c.text_extents("grow.")
if tx2<0: tx2=int(W+tx2-e2[2]-e2[0])
word("won't",tx1,ty1)
if not os.environ.get('FRONT2'): word("grow.",tx2,ty2)
s.flush()
base=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR).astype(np.float32)
A=np.zeros((H,W),np.float32); C=np.zeros((H,W,3),np.float32)
h_,w_=al.shape; ya,yb=max(0,py),min(H,py+h_); xa,xb=max(0,px),min(W,px+w_)
A[ya:yb,xa:xb]=al[ya-py:yb-py,xa-px:xb-px]; C[ya:yb,xa:xb]=cut[ya-py:yb-py,xa-px:xb-px]
sh=cv2.GaussianBlur(A,(0,0),14); sh=cv2.warpAffine(sh,np.float32([[1,0,10],[0,1,12]]),(W,H)); base=base*(1-0.2*sh[...,None])
res=np.clip(base*(1-A[...,None])+C*A[...,None],0,255).astype(np.uint8)
if os.environ.get('FRONT2'):
    rb=np.ascontiguousarray(cv2.cvtColor(res,cv2.COLOR_BGR2BGRA)); b2=bytearray(rb.tobytes()); s=cairo.ImageSurface.create_for_data(b2,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.select_font_face('Anton')
    word("grow.",tx2,ty2); s.flush(); res=cv2.cvtColor(np.frombuffer(bytes(b2),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)
cv2.imwrite(out,res); cv2.imwrite(out.replace('.png','_phone.png'),cv2.resize(res,(320,180),interpolation=cv2.INTER_AREA))
