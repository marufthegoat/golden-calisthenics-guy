import cv2, numpy as np, sys
from scipy import ndimage as nd
P=250
src=sys.argv[4] if len(sys.argv)>4 else 'c1.png'
im=cv2.imread(src); im=cv2.copyMakeBorder(im,0,0,P,P,cv2.BORDER_CONSTANT,value=(0xE6,0xEF,0xF4)); H,W=im.shape[:2]
bg=np.array([0xE6,0xEF,0xF4],np.uint8)
body=np.any(np.abs(im.astype(int)-bg.astype(int))>12,axis=2)
yy,xx=np.mgrid[0:H,0:W]
aL,aR=float(sys.argv[1]),float(sys.argv[2])
fR=np.interp(yy,[1340,1850,1885,2500],[1050+P,1045+P,1082+P,1082+P])
selL=(yy>=1300)&(xx<395+P)
selR=(yy>=1340)&(xx>=fR)&(yy<2400)
pivL=(285+P,1300); pivR=(1115+P,1340)
B=(0xC1,0xCF,0x7C); S=(0x95,0xA5,0x4F); D=(21,21,21)
out=im.copy()
parts=[]
for sel,piv,ang in ((selL,pivL,aL),(selR,pivR,aR)):
    m=body&sel; lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    M=cv2.getRotationMatrix2D(piv,ang,1.0)
    img=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR)
    F=cv2.warpAffine(m.astype(np.uint8)*255,M,(W,H))>127
    band=(m&(yy<piv[1]+14)).astype(np.uint8)*255
    cutF=nd.binary_dilation(cv2.warpAffine(band,M,(W,H))>60,iterations=6)
    parts.append((m,img,F,cutF,piv))
removed=parts[0][0]|parts[1][0]
out[removed]=bg
rem=body&~removed
# outline where hip/torso lost contact with forearm (not at elbow cut)
for (m,img,F,cutF,piv) in parts:
    near=(xx-piv[0])**2+(yy-piv[1])**2<130**2
    e=rem&nd.binary_dilation(m,iterations=10)&~near
    out[e]=D
newbody=rem.copy()
for (m,img,F,cutF,piv) in parts:
    R=130
    near=(xx-piv[0])**2+(yy-piv[1])**2<R**2
    pts=np.column_stack(np.where((rem|F)&near))[:,::-1].astype(np.int32)
    hull=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(hull,cv2.convexHull(pts),1); hull=hull.astype(bool)
    joint=hull&~rem&~F
    out[joint]=B
    out[joint&(yy>piv[1]-10)]=S
    out[F]=img[F]
    fe=F&~nd.binary_erosion(F,iterations=10)&~cutF
    out[fe]=D
    newbody|=F|hull
# outer outline around elbow joints
for (m,img,F,cutF,piv) in parts:
    near=(xx-piv[0])**2+(yy-piv[1])**2<170**2
    ring=newbody&~nd.binary_erosion(newbody,iterations=10)&near
    out[ring]=D
ys,xs=np.where(np.any(np.abs(out.astype(int)-bg.astype(int))>12,axis=2))
out=out[max(0,ys.min()-40):ys.max()+40, max(0,xs.min()-60):xs.max()+60]
cv2.imwrite(sys.argv[3],out)
