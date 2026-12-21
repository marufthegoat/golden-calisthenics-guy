import cv2,numpy as np,json,sys
base,inp,out=sys.argv[1:4]; A=float(sys.argv[4]) if len(sys.argv)>4 else 0.35; STEPS=int(sys.argv[5]) if len(sys.argv)>5 else 14
img=cv2.imread(inp).astype(np.float32); idm=cv2.imread(base+'_id.png').astype(np.int32); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
skip=('Hair','Dumbbell','Shorts','Waistband','Eye','HeadMerged','PlanarHead','NeckFill')
H,W=key.shape
Jxx=np.zeros((H,W),np.float32);Jxy=np.zeros((H,W),np.float32);Jyy=np.zeros((H,W),np.float32); M=np.zeros((H,W),np.float32)
for k in np.unique(key):
    if k<=0 or k>len(ids) or str(ids[k-1]).startswith(skip): continue
    m=(key==k).astype(np.uint8)
    if m.sum()<800: continue
    dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    gx=cv2.Sobel(dt,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(dt,cv2.CV_32F,0,1,ksize=3)
    sel=m>0
    Jxx[sel]=(gx*gx)[sel]; Jxy[sel]=(gx*gy)[sel]; Jyy[sel]=(gy*gy)[sel]; M[sel]=1
s=10
Jxx=cv2.GaussianBlur(Jxx,(0,0),s);Jxy=cv2.GaussianBlur(Jxy,(0,0),s);Jyy=cv2.GaussianBlur(Jyy,(0,0),s)
# minor eigenvector = direction along edges
th=0.5*np.arctan2(2*Jxy,Jxx-Jyy)+np.pi/2
vx=np.cos(th).astype(np.float32); vy=np.sin(th).astype(np.float32)
rng=np.random.RandomState(2); noise=rng.rand(H,W).astype(np.float32)
noise=cv2.GaussianBlur(noise,(0,0),0.8)
gx_,gy_=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
acc=noise.copy(); cnt=1.0
for sgn in (1,-1):
    px,py=gx_.copy(),gy_.copy()
    for i in range(STEPS):
        dx=cv2.remap(vx,px,py,cv2.INTER_LINEAR); dy=cv2.remap(vy,px,py,cv2.INTER_LINEAR)
        # keep consistent orientation with start
        flip=np.sign(dx*vx+dy*vy); flip[flip==0]=1
        px=px+sgn*dx*flip*1.5; py=py+sgn*dy*flip*1.5
        acc+=cv2.remap(noise,px,py,cv2.INTER_LINEAR); cnt+=1
lic=acc/cnt; lic=(lic-lic[M>0].mean())/ (lic[M>0].std()+1e-6)
import os
if os.environ.get('REDONLY'):
    I=img; red=((I[...,2]-np.maximum(I[...,1],I[...,0]))>int(os.environ.get('REDT','35'))).astype(np.uint8)
    M=M*red
    # groove shadows between muscles inside red
    edg=np.zeros((H,W),np.uint8)
    for dy,dx in ((0,1),(1,0)):
        edg|=(key!=np.roll(np.roll(key,dy,0),dx,1)).astype(np.uint8)
    d=cv2.distanceTransform((1-edg).astype(np.uint8),cv2.DIST_L2,5)
    ao=np.exp(-d/float(os.environ.get('AOR','7')))*red
    ao=cv2.GaussianBlur(ao.astype(np.float32),(0,0),1.5)
    img=img*(1-float(os.environ.get('AOA','0.45'))*ao[...,None])
mm=cv2.GaussianBlur(cv2.erode((M>0).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),2)
t=np.clip(lic,-2.5,2.5)*mm
dark=np.clip(-t,0,None)/2.5; light=np.clip(t,0,None)/2.5
if os.environ.get('STREAK'):
    st=np.clip((t-1.0)/0.5,0,1)*mm
    st=cv2.GaussianBlur(st,(0,0),0.7)
    HC=np.array([140,150,255],np.float32)
    img=img+(HC-img)*np.clip(0.55*st[...,None],0,1)
    cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8)); raise SystemExit
img=img*(1-A*dark[...,None]); HL=np.array([110,130,245],np.float32); img=img+(HL-img)*np.clip(A*0.3*light[...,None],0,1)
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8))
