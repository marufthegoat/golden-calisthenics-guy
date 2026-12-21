import cv2, numpy as np, sys
base,lined,out,HR=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
img=cv2.imread(base+'.png').astype(np.float32); L=cv2.imread(lined)
idm=cv2.imread(base+'_id.png').astype(int); key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
fg=(key!=key[0,0])
H=np.zeros(fg.shape,bool); H[:HR,:]=True
m=(fg&H).astype(np.float32)
feather=np.clip((HR+25-np.arange(fg.shape[0]))/50.0,0,1)[:,None]   # fade out across chin/neck
S=26
num=cv2.GaussianBlur(img*m[...,None],(0,0),S); den=cv2.GaussianBlur(m,(0,0),S)[...,None]+1e-6
bl=num/den
pal=np.array([[10,8,8],[26,23,22],[61,54,52]],np.float32)  # BGR of ramp tones
d=((bl[...,None,:]-pal[None,None])**2).sum(-1); q=pal[d.argmin(-1)]
w=(fg[...,None]*feather[...,None]*np.ones((1,1,1)))
w=w*(1.0)
res=L.astype(np.float32)
inside=fg&(np.arange(fg.shape[0])[:,None]<HR+25)
# keep outer outline from lined image: outline pixels are near-black in L and near the fg edge
edge=cv2.dilate((~fg).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))>0
sel=inside&~edge
res[sel]=q[sel]*w[sel]+res[sel]*(1-w[sel])
cv2.imwrite(out,res.astype(np.uint8))
