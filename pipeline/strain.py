import cv2,numpy as np,json,math,cairocffi as cairo,sys
base,src,out=sys.argv[1:4]
img=cv2.imread(src); H,W=img.shape[:2]
idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
def mask(pred): return np.isin(key,[i+1 for i,n in enumerate(ids) if pred(n)]).astype(np.uint8)
face=mask(lambda n:n=='HeadMerged'); hair=mask(lambda n:n.startswith('Hair'))
hands=mask(lambda n:n.startswith('HandMerged'))
neck=mask(lambda n:any(k in n.lower() for k in ('neckfill','sternocleido','platysma')))
res=img.copy()
# --- trembling: faint offset ghosts of the hands behind
for dx,dy,a in ((-14,-6,0.28),(12,5,0.22)):
    M=np.float32([[1,0,dx],[0,1,dy]])
    hg=cv2.warpAffine(hands,M,(W,H)); sg=cv2.warpAffine(img,M,(W,H))
    m=(hg>0)&(hands==0)
    edge=cv2.morphologyEx(hg,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8))>0
    res[m]=(res[m]*(1-a)+sg[m]*a).astype(np.uint8)
    res[edge&(hands==0)]=(res[edge&(hands==0)]*(1-a*1.6)+np.array([20,20,20])*a*1.6).astype(np.uint8)
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
# --- shake marks beside each hand
n_,lab,st,cen=cv2.connectedComponentsWithStats(hands)
for i in range(1,n_):
    if st[i,4]<3000: continue
    x,y,w,h=st[i,:4]; cx,cy=cen[i]
    for side in (-1,):
        for k in range(3):
            r=max(w,h)*0.62+k*38; a0=math.pi if side<0 else 0
            c.new_sub_path(); c.arc(cx,cy,r,a0-0.32+k*0.05,a0+0.32-k*0.05) if side>0 else c.arc(cx,cy,r,a0-0.32+k*0.05,a0+0.32-k*0.05)
            c.set_source_rgb(0,0,0); c.set_line_width(22-k*4); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(11-k*2.5); c.stroke()
# --- anime throbbing vein mark on temple (upper back of visible face, near hairline)
fy,fx=np.where(face>0)
hy=np.where(hair>0)
# pick point on face just below hair, toward the ear side (max x)
cand=(face>0)&(cv2.dilate(hair,np.ones((25,25),np.uint8))>0)
cy_,cx_=np.where(cand)
sel=cx_>np.percentile(cx_,70)
tx,ty=int(sys.argv[4]),int(sys.argv[5])
R=float(sys.argv[6])
def vein_mark(x,y,R,rot):
    c.save(); c.translate(x,y); c.rotate(rot)
    for q in range(4):
        c.save(); c.rotate(q*math.pi/2)
        c.move_to(R*0.18,R*0.9); c.curve_to(R*0.18,R*0.35,R*0.35,R*0.18,R*0.9,R*0.18)
        c.restore()
    c.set_source_rgb(0.25,0.0,0.0); c.set_line_width(R*0.42); c.stroke_preserve() if False else None
    for q in range(4):
        c.save(); c.rotate(q*math.pi/2)
        c.move_to(R*0.18,R*0.9); c.curve_to(R*0.18,R*0.35,R*0.35,R*0.18,R*0.9,R*0.18)
        c.restore()
    c.set_source_rgb(0.08,0.0,0.0); c.set_line_width(R*0.42); c.stroke()
    for q in range(4):
        c.save(); c.rotate(q*math.pi/2)
        c.move_to(R*0.18,R*0.9); c.curve_to(R*0.18,R*0.35,R*0.35,R*0.18,R*0.9,R*0.18)
        c.restore()
    c.set_source_rgb(0.85,0.12,0.1); c.set_line_width(R*0.24); c.stroke()
    c.restore()
vein_mark(tx,ty,R,0.3)
# --- bulging neck vein: path down the visible neck
ny,nx=np.where(neck>0)
if False:
    top=ny.min()+int((ny.max()-ny.min())*0.08); bot=ny.min()+int((ny.max()-ny.min())*0.55)
    pts=[]
    for yy in np.linspace(top,bot,7):
        xs=nx[np.abs(ny-yy)<6]
        if len(xs): pts.append((np.percentile(xs,35),yy))
    if len(pts)>3:
        p=np.array(pts); 
        def path(o):
            c.move_to(p[0][0]+o,p[0][1])
            for i in range(1,len(p)-1,2):
                c.curve_to(p[i][0]+o+18,p[i][1],p[i][0]+o-12,p[i+1][1],p[i+1][0]+o,p[i+1][1])
        path(0); c.set_source_rgba(0.35,0.18,0.0,0.75); c.set_line_width(26); c.stroke()
        path(0); c.set_source_rgba(0.98,0.78,0.3,1); c.set_line_width(15); c.stroke()
        path(-4); c.set_source_rgba(1,0.97,0.8,0.95); c.set_line_width(5); c.stroke()
s.flush()
L=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
a=L[...,3:4]; col=L[...,:3]/np.maximum(a,1e-4)*255
out_=res.astype(np.float32)*(1-a)+col*a
cv2.imwrite(out,np.clip(out_,0,255).astype(np.uint8))
print('vein at',tx,ty)
