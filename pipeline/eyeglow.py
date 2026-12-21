import cv2,numpy as np,json,sys,os
base=sys.argv[1]; out=sys.argv[2]; G=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
img=cv2.imread(out).astype(np.float32); idm=cv2.imread(base+'_id.png').astype(np.int32)
ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
m=np.isin(key,[i+1 for i,n in enumerate(ids) if str(n).startswith('Eye')]).astype(np.uint8)
if m.sum()==0: sys.exit()
area=m.sum(); H=img.shape[0]
# glow radius scales with eye size on screen
r=float(np.clip(np.sqrt(area)*0.5,3.0,14.0))
g=cv2.GaussianBlur(m.astype(np.float32),(0,0),r); g=np.clip(g/max(g.max(),1e-6),0,1)*(0.75 if area<400 else 0.45)*G
img=img*(1-g[...,None])+255*g[...,None] if G>0 else img
mf=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
n_,lab_=cv2.connectedComponents(mf)
core=cv2.erode(mf,np.ones((5,5),np.uint8)) if area>200 else mf
for i in range(1,n_):
    reg=(lab_==i)&(core>0)
    if reg.sum()==0: continue
    col=np.percentile(img[(lab_==i)&(m>0)].reshape(-1,3),75,axis=0)
    img[reg]=col
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8))
