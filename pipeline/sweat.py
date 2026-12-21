import cv2,numpy as np,json,math,cairocffi as cairo,sys
base,src,out=sys.argv[1:4]
img=cv2.imread(src); H,W=img.shape[:2]
idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
face=np.isin(key,[ids.index('HeadMerged')+1]).astype(np.uint8)
face=cv2.erode(face,np.ones((9,9),np.uint8))
ys,xs=np.where(face); rng=np.random.RandomState(11)
# hairline = topmost face pixel per column
cols=np.unique(xs); tops={c:ys[xs==c].min() for c in cols}; bots={c:ys[xs==c].max() for c in cols}
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
def streak(x0,y0,L,w):
    pts=[];x=x0;y=y0
    for i in range(30):
        pts.append((x,y)); y+=L/30; x+=rng.normal(0,w*0.12)+0.8
    def path(off,ww):
        c.move_to(pts[0][0]+off,pts[0][1])
        for (px,py) in pts[1:]: c.line_to(px+off,py)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    path(w*0.18,w); c.set_source_rgba(0.45,0.25,0.0,0.5); c.set_line_width(w*1.0); c.stroke()
    path(0,w); c.set_source_rgba(1.0,0.9,0.55,0.6); c.set_line_width(w*0.75); c.stroke()
    path(-w*0.15,w); c.set_source_rgba(1,1,1,1); c.set_line_width(w*0.3); c.stroke()
    ex,ey=pts[-1]; bead(ex,ey+w*0.3,w*0.8)
def bead(x,y,r):
    c.save(); c.translate(x,y); c.scale(1,1.25)
    c.arc(r*0.15,r*0.2,r,0,2*math.pi); c.set_source_rgba(0.45,0.25,0.0,0.4); c.fill()
    c.arc(0,0,r*0.85,0,2*math.pi); c.set_source_rgba(1.0,0.86,0.45,0.45); c.fill()
    c.arc(-r*0.35,-r*0.35,r*0.32,0,2*math.pi); c.set_source_rgba(1,1,1,1); c.fill(); c.restore()
ccols=sorted(cols); n=len(ccols)
for f in (0.08,0.22,0.38,0.52,0.66,0.8,0.92):
    cx=ccols[int(f*n)]; t=tops[cx]; b=bots[cx]
    L=(b-t)*rng.uniform(0.35,0.7); streak(cx,t+8,L,rng.uniform(16,21))
for i in range(9):
    cx=ccols[int(rng.uniform(0.05,0.9)*n)]; t=tops[cx]; bead(cx,t+rng.uniform(15,110),rng.uniform(7,11))
BK=['neckfill','sternocleido','trapezius','platysma','deltoid','pectoralis','splenius','scalen','levator scap','omohyoid','sternohyoid']
body=np.isin(key,[i+1 for i,n in enumerate(ids) if any(k in n.lower() for k in BK)]).astype(np.uint8)
hy0=ys.min(); hy1=ys.max()
body[:hy0]=0; body[min(H,hy1+int((hy1-hy0)*2.2)):]=0
body=cv2.erode(body,np.ones((7,7),np.uint8))
by,bx=np.where(body)
if len(by):
    for i in range(int(len(by)**0.5/40)):
        j=rng.randint(len(by)); y0_,x0_=by[j],bx[j]
        if y0_>hy1+(hy1-hy0)*1.6: continue
        streak(x0_,y0_,rng.uniform(120,300),rng.uniform(11,15))
    for i in range(int(len(by)**0.5/18)):
        j=rng.randint(len(by)); bead(bx[j],by[j],rng.uniform(5,8))
layer=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
m=cv2.GaussianBlur(np.maximum(face,body).astype(np.float32),(0,0),2)[...,None]
a=layer[...,3:4]*m; col=layer[...,:3]/np.maximum(layer[...,3:4],1e-4)
res=img.astype(np.float32)/255*(1-a)+col*a
# falling drip below the lowest face point (chin/nose), not masked
yb=ys.max(); xb=int(xs[ys>=yb-3].mean())
def realdrop(res,x,y,r,stretch=1.35):
    x=int(x);y=int(y); R=int(r*2.6)
    y0=max(0,y-R);y1=min(H,y+R);x0=max(0,x-R);x1=min(W,x+R)
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    dx=(xx-x)/r; dy=(yy-y)/r
    # teardrop: circle bottom, tapered top
    top=dy<0; rad=np.where(top,np.sqrt(dx**2+(dy/(stretch*1.6))**2)+np.clip(-dy/(stretch*1.6),0,1)*0.55*np.abs(dx)*0,np.sqrt(dx**2+dy**2))
    taper=np.where(top,1-np.clip(-dy/(stretch*2.2),0,1),1.0)
    inside=(np.abs(dx)<=taper*np.sqrt(np.clip(1-np.where(top,0,dy**2),0,1))+1e-6)&(dy>-stretch*2.2)&(dy<1)
    inside&=np.where(top,True,dx**2+dy**2<=1)
    a=cv2.GaussianBlur(inside.astype(np.float32),(0,0),0.9)
    # refraction: sample flipped/shrunk background behind drop
    sx=np.clip(x-(dx*r*0.55),0,W-1).astype(np.float32); sy=np.clip(y-(dy*r*0.55),0,H-1).astype(np.float32)
    refr=cv2.remap(res.astype(np.float32),sx,sy,cv2.INTER_LINEAR)
    refr=np.clip(refr*0.75+np.array([40,150,215],np.float32)*0.25,140,255)
    # darker rim at edges, brighter core
    edge=np.clip(1-cv2.GaussianBlur(cv2.erode(inside.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.5),0,1)
    col=refr*(1-0.45*edge[...,None])
    # specular highlight upper-left + small caustic lower-right
    hl=np.exp(-(((dx+0.35)/0.22)**2+((dy+0.2)/0.32)**2))
    ca=np.exp(-(((dx-0.25)/0.25)**2+((dy-0.55)/0.12)**2))*0.6
    col=col+(255-col)*np.clip(hl+ca,0,1)[...,None]
    reg=res[y0:y1,x0:x1].astype(np.float32)
    res[y0:y1,x0:x1]=(reg*(1-a[...,None])+col*a[...,None]).astype(res.dtype)
    return res
res=np.clip(res*255,0,255).astype(np.uint8)
yb=ys.max(); xb=int(xs[ys>=yb-3].mean())
# drop still clinging to chin + two falling, slightly stretched, plus tiny trailing droplet
res=realdrop(res,xb+2,yb+6,12,1.0)
res=realdrop(res,xb-6,yb+95,17,1.5)
res=realdrop(res,xb-14,yb+215,13,1.7)
res=realdrop(res,xb-4,yb+150,5,1.0)
cv2.imwrite(out,res)
