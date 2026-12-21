import cv2, numpy as np, sys
from scipy import ndimage as nd
P=250
im=cv2.imread('c1.png'); im=cv2.copyMakeBorder(im,0,0,P,P,cv2.BORDER_CONSTANT,value=(0xE6,0xEF,0xF4)); H,W=im.shape[:2]
bg=np.array([0xE6,0xEF,0xF4],np.uint8)
body=np.any(np.abs(im.astype(int)-bg.astype(int))>12,axis=2)
yy,xx=np.mgrid[0:H,0:W]
aL,aR=float(sys.argv[1]),float(sys.argv[2])
def part(sel,pivot,ang):
    m=(body&sel)
    lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    M=cv2.getRotationMatrix2D(pivot,ang,1.0)
    img=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR)
    mm=cv2.warpAffine(m.astype(np.uint8)*255,M,(W,H),flags=cv2.INTER_LINEAR)>127
    return m,img,mm
pl=(290+P,1300); pr=(1110+P,1340)
Lm,Li,Lr=part((yy>=1295)&(xx<395+P),pl,aL)
Rm,Ri,Rr=part((yy>=1335)&(xx>=1030+P)&(yy<2400),pr,aR)
out=im.copy(); out[Lm|Rm]=bg
rem=body&~(Lm|Rm); cut=rem&nd.binary_dilation(Lm|Rm,iterations=10); out[cut]=(21,21,21)
skin=(0xC1,0xCF,0x7C)
for (p,img,mm) in ((pl,Li,Lr),(pr,Ri,Rr)):
    cv2.circle(out,p,62,(21,21,21),-1,cv2.LINE_AA); cv2.circle(out,p,51,skin,-1,cv2.LINE_AA)
    out[mm]=img[mm]
    out[mm&~nd.binary_erosion(mm,iterations=10)]=(21,21,21)
ys,xs=np.where(np.any(np.abs(out.astype(int)-bg.astype(int))>12,axis=2))
out=out[max(0,ys.min()-40):ys.max()+40, max(0,xs.min()-60):xs.max()+60]
cv2.imwrite(sys.argv[3],out)
