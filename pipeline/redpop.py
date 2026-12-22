# Brighten the red anatomy so it separates from the dark props behind it. redpop.py in.png out.png mask.png gain sat
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1]); mk=cv2.imread(sys.argv[3],0)>0; g=float(sys.argv[4]); sat=float(sys.argv[5])
f=im.astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]
red=mk&(R>G+35)&(R>B+35)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[...,2]=np.where(red,np.clip(hsv[...,2]*g,0,255),hsv[...,2]); hsv[...,1]=np.where(red,np.clip(hsv[...,1]*sat,0,255),hsv[...,1])
res=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
# feather the boundary
w=cv2.GaussianBlur(red.astype(np.float32),(5,5),0)[...,None]
cv2.imwrite(sys.argv[2],(res*w+im*(1-w)).astype(np.uint8)); print('red px',int(red.sum()))
