import cv2, numpy as np, sys
from scipy import ndimage as nd
im=cv2.imread('t2body.png'); im=cv2.copyMakeBorder(im,0,0,200,200,cv2.BORDER_CONSTANT,value=(0xE6,0xEF,0xF4)); H,W=im.shape[:2]
bg=np.array([0xE6,0xEF,0xF4],np.uint8)
body=np.any(np.abs(im.astype(int)-bg.astype(int))>12,axis=2)
yy,xx=np.mgrid[0:H,0:W]
aL,aR=float(sys.argv[1]),float(sys.argv[2])
def part(sel,pivot,ang):
    m=(body&sel).astype(np.uint8)
    lab,n=nd.label(m); 
    if n>1:
        sz=nd.sum(m,lab,range(1,n+1)); m=(lab==np.argmax(sz)+1).astype(np.uint8)
    M=cv2.getRotationMatrix2D(pivot,ang,1.0)
    img=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0))
    mm=cv2.warpAffine(m*255,M,(W,H),flags=cv2.INTER_LINEAR)>127
    return m.astype(bool),img,mm
pl=(530,1105); pr=(1305,1140)
Lm,Li,Lr=part((yy>=1100)&(xx<625),pl,aL)
Rm,Ri,Rr=part((yy>=1135)&(xx>=1245)&(yy<1960),pr,aR)
out=im.copy()
out[Lm|Rm]=bg
rem=body&~(Lm|Rm)
cut=rem&nd.binary_dilation(Lm|Rm,iterations=9)
out[cut]=(21,21,21)
dark=np.array([21,21,21],np.uint8); skin=np.array([0xC1,0xCF,0x7C],np.uint8)
for (p,img,mm) in ((pl,Li,Lr),(pr,Ri,Rr)):
    cv2.circle(out,p,64,(21,21,21),-1); cv2.circle(out,p,54,tuple(int(v) for v in skin),-1)
    out[mm]=img[mm]
    edge=mm&~nd.binary_erosion(mm,iterations=9)
    out[edge]=dark
cv2.imwrite(sys.argv[3],out)
