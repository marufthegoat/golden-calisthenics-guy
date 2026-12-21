import cv2,numpy as np,sys,os
red=cv2.imread(sys.argv[1]); gry=cv2.imread(sys.argv[2]); out=sys.argv[3]
MG=float(os.environ.get('MG','34')); BW=float(os.environ.get('BW','9')); AMP=float(os.environ.get('AMP','10'))
d=(np.abs(red.astype(int)-gry.astype(int)).sum(2)>40).astype(np.uint8)
if os.environ.get('REDWIN'): R_=red.astype(int); d=d*((R_[...,2]-np.maximum(R_[...,1],R_[...,0]))>int(os.environ.get('REDWIN'))).astype(np.uint8)
d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(d); mx=st[1:,4].max(); reg=np.isin(lab,[i for i in range(1,n) if st[i,4]>0.2*mx]).astype(np.uint8)
if os.environ.get('WINBASE'):
    import json
    wb=os.environ['WINBASE']; ids=json.load(open(wb+'_ids.json')); wn=set(json.load(open(wb+'_win.json')))
    idm=cv2.imread(wb+'_id.png').astype(np.int32); key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
    reg=np.isin(key,[i+1 for i,nm in enumerate(ids) if nm in wn]).astype(np.uint8)
    gmask=(np.abs(gry.astype(int)-gry[3,3].astype(int)).sum(2)>40).astype(np.uint8)
    reg=reg*gmask
    reg=cv2.morphologyEx(reg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
    n,lab,st,_=cv2.connectedComponentsWithStats(reg); mx=st[1:,4].max(); reg=np.isin(lab,[i for i in range(1,n) if st[i,4]>0.2*mx]).astype(np.uint8)
reg=cv2.morphologyEx(reg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
dt=cv2.distanceTransform(reg,cv2.DIST_L2,5)
H,W=reg.shape; rng=np.random.RandomState(4)
nz=cv2.resize(rng.rand(H//60+2,W//60+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz=(nz-0.5)*2
nz2=cv2.resize(rng.rand(H//18+2,W//18+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); nz2=(nz2-0.5)*2
thr=MG+AMP*nz+AMP*float(os.environ.get("HF","0.12"))*nz2
win=(dt>thr).astype(np.uint8)
win=cv2.morphologyEx(win,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
n,lab,st,_=cv2.connectedComponentsWithStats(win); mx=st[1:,4].max(); win=np.isin(lab,[i for i in range(1,n) if st[i,4]>0.2*mx]).astype(np.uint8)
band=cv2.dilate(win,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*BW+1),int(2*BW+1))))
band=band*reg
res=gry.copy().astype(np.float32)
# skin cut edge: pale, shaded darker toward the inside lip
bd=cv2.distanceTransform(1-win,cv2.DIST_L2,5)
edge=(band>0)&(win==0)
sk=np.array([float(v) for v in os.environ.get('SKC','176,176,180').split(',')],np.float32)
f=np.clip(bd/BW,0,1)[...,None]
res[edge]=(sk*(0.78+0.22*f))[edge]
# cavity shadow just inside the window
cav=cv2.GaussianBlur((1-win).astype(np.float32),(0,0),6)*win
rr=red.astype(np.float32)*(1-0.55*cav[...,None])
res[win>0]=rr[win>0]
o=res.astype(np.uint8)
for m,th in ((win,4),):
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(o,cs,-1,(14,12,12),th,cv2.LINE_AA)
# keep original silhouette outline on top where band touches body edge
sil=(gry.astype(int).sum(2)<60)&(reg>0)
o[sil]=gry[sil]
cv2.imwrite(out,o)
