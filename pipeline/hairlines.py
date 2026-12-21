import cv2, numpy as np, json, sys
base,img_in,out=sys.argv[1],sys.argv[2],sys.argv[3]
ids=json.load(open(base+'_ids.json')); a=cv2.medianBlur(cv2.imread(base+'_id.png'),3).astype(int)
key=(a[...,2]//8)+((a[...,1]//8)<<5)+((a[...,0]//8)<<10)
H=np.isin(key,[i+1 for i,n in enumerate(ids) if str(n).startswith('Hair')])
H=cv2.morphologyEx(H.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
e=cv2.dilate(H,np.ones((3,3),np.uint8))-cv2.erode(H,np.ones((3,3),np.uint8))
im=cv2.imread(img_in)
import os
SL=int(os.environ.get('STRANDLEN','0'))
if SL:
    key2=key.copy(); key2[~(H>0)]=-1
    bd=np.zeros(key.shape,bool)
    for dy,dx in ((0,1),(1,0)):
        k2=np.roll(np.roll(key2,dy,0),dx,1); bd|=(k2!=key2)&(key2>=0)&(k2>=0)
    bd=bd.astype(np.uint8); n_,lab,st,_=cv2.connectedComponentsWithStats(bd,8)
    keep=np.isin(lab,[i for i in range(1,n_) if max(st[i,2],st[i,3])>=SL])
    a_=float(os.environ.get('STRANDA','0.55'))
    sc_=np.array([int(x) for x in os.environ.get('STRANDC','4,4,5').split(',')])
    keep=keep&(cv2.erode(H,np.ones((5,5),np.uint8))>0)
    im[keep]=(im[keep]*(1-a_)+sc_*a_).astype(np.uint8)
im[e>0]=(8,8,10)
near=cv2.dilate(H,np.ones((7,7),np.uint8))>0
bgc=np.array([230,239,244]); d=np.abs(im.astype(int)-bgc).sum(2)
rim_=cv2.dilate(e,np.ones((5,5),np.uint8))>0
spk=near&rim_&~(cv2.erode(H,np.ones((7,7),np.uint8))>0)&(d>30)&(im.mean(2)>70); im[spk]=(8,8,10)
cv2.imwrite(out,im); np.save(base+'_hairmask.npy',H>0)
