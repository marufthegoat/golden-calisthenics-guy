import cv2, numpy as np, sys
base=sys.argv[1]; out=sys.argv[2]
img=cv2.imread(base+'.png'); idm=cv2.imread(base+'_id.png').astype(np.int32)
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
bgk=key==key[0,0]
fg=~bgk
diff=np.zeros(key.shape,bool)
for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
    k2=np.roll(np.roll(key,dy,0),dx,1); diff|=(k2!=key)
inner=diff&fg
inner=cv2.dilate(inner.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))>0
fgm=fg.astype(np.uint8)
fgm=cv2.morphologyEx(fgm,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
outer=cv2.dilate(fgm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))-cv2.erode(fgm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
res=img.copy()
res[inner>0]=(20,20,20)
res[outer>0]=(20,20,20)
cv2.imwrite(out,res)
