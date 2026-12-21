import cv2, numpy as np, sys
im=cv2.imread(sys.argv[1]); K=int(sys.argv[3])
bg=np.array([230,239,244]); fg=np.abs(im.astype(int)-bg).sum(2)>30
m=np.zeros(fg.shape,np.uint8); cv2.ellipse(m,(600,250),(92,120),0,0,360,1,-1)
HM=np.load(sys.argv[4]) if len(sys.argv)>4 else np.zeros(fg.shape,bool)
m=(m>0)&~cv2.dilate(HM.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&cv2.erode(fg.astype(np.uint8),np.ones((25,25),np.uint8)).astype(bool)
src=im.copy(); src[~fg]=(10,8,8)
md=cv2.medianBlur(src,K); md=cv2.medianBlur(md,K)
pal=np.array([[0,0,0],[5,4,4],[10,8,8],[17,15,14],[26,23,22],[42,36,34],[64,57,54]],np.float32)
p=md[m].astype(np.float32); d=((p[:,None,:]-pal[None])**2).sum(-1)
idx=np.minimum(d.argmin(1),int(__import__('os').environ.get('FMAX','3')))
out=im.copy(); out[m]=pal[idx].astype(np.uint8)
cv2.imwrite(sys.argv[2],out)
