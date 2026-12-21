import cv2, numpy as np, sys
im=cv2.imread(sys.argv[1]); bg=np.array([230,239,244])
fg=(np.abs(im.astype(int)-bg).sum(2)>40).astype(np.uint8)
cl=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
gap=(cl>0)&(fg==0); keep=np.zeros_like(gap); keep[150:330,440:530]=True; keep[150:330,670:760]=True; gap&=keep
im[gap]=(21,21,21)
# also any light pixels fully surrounded inside the head
cv2.imwrite(sys.argv[2],im)
