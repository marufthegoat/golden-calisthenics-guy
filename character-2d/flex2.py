import cv2, numpy as np, sys
from scipy import ndimage as nd
P=520; T=60
im=cv2.imread('c1.png'); im=cv2.copyMakeBorder(im,T,0,P,P,cv2.BORDER_CONSTANT,value=(0xE6,0xEF,0xF4)); H,W=im.shape[:2]
bgc=np.array([0xE6,0xEF,0xF4],np.uint8)
body=np.any(np.abs(im.astype(int)-bgc.astype(int))>12,axis=2)
yy,xx=np.mgrid[0:H,0:W]
Y=lambda v: v+T; X=lambda v: v+P
a1L,a2L=float(sys.argv[1]),float(sys.argv[2]); a1R,a2R=-a1L,-a2L
fL=np.interp(yy,[Y(860),Y(1150),Y(1300),Y(2500)],[X(405),X(392),X(395),X(395)])
fR=np.interp(yy,[Y(860),Y(1300),Y(1339),Y(1340),Y(1850),Y(1885),Y(2500)],[X(1000),X(1006),X(1006),X(1004),X(1004),X(1036),X(1036)])
armL=body&(yy>=Y(860))&(xx<=fL)&(yy<Y(2400))
dk=np.all(im<60,axis=2)
armR=body&(yy>=Y(860))&(xx>=fR)&(yy<Y(2400))&~((xx<X(1030))&(yy>=Y(1340)))
def big(m):
    lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); return lab==(np.argmax(sz)+1)
armL=big(armL); armR=big(armR)
cutyL=Y(962)-62*((xx-X(305))/100.0)**2; cutyR=Y(962)-62*((xx-X(1110))/100.0)**2
below=np.where(xx<X(655),yy>=cutyL,yy>=cutyR)
band=(xx>=X(1000))&(xx<X(1034))&(yy>=Y(1340))&(yy<Y(2300))
torso=body&~((armL|armR)&below)&~(band&dk)
torso=torso&~(band&~nd.binary_opening(torso,iterations=6))
B=(0xC1,0xCF,0x7C); S=(0x95,0xA5,0x4F); D=(21,21,21)
out=np.empty_like(im); out[:]=bgc
UU=[]; AP=[(X(408),Y(985)),(X(1004),Y(985))]
def rot(p,a): return np.vstack([cv2.getRotationMatrix2D(p,a,1.0),[0,0,1]])
def warpm(m,M): return cv2.warpAffine(m.astype(np.uint8)*255,M[:2],(W,H))>127
def edge(m,it=10): return m&~nd.binary_erosion(m,iterations=it)
for arm,sh,el,a1,a2 in ((armL,(X(300),Y(915)),(X(290),Y(1300)),a1L,a2L),(armR,(X(1110),Y(915)),(X(1115),Y(1340)),a1R,a2R)):
    up=arm&(yy<el[1]); fo=arm&(yy>=el[1])
    M1=rot(sh,a1); e2=(M1@np.array([el[0],el[1],1]))[:2]; M2=rot(tuple(e2),a2)@M1
    U=warpm(up,M1); topc=nd.binary_dilation(warpm(up&(yy<Y(875)),M1),iterations=8); Ui=cv2.warpAffine(im,M1[:2],(W,H)); F=warpm(fo,M2); Fi=cv2.warpAffine(im,M2[:2],(W,H))
    cutU=nd.binary_dilation(warpm(up&(yy>el[1]-14),M1),iterations=6)
    cutF=nd.binary_dilation(warpm(fo&(yy<el[1]+14),M2),iterations=6)
    U=U&~topc
    out[U]=Ui[U]; out[edge(U)&~cutU]=D
    ex,ey=int(e2[0]),int(e2[1]); near=(xx-ex)**2+(yy-ey)**2<140**2
    Uc=U&~nd.binary_dilation(cutU,iterations=22); Fc=F&~nd.binary_dilation(cutF,iterations=22)
    pts=np.column_stack(np.where((Uc|Fc)&near))[:,::-1].astype(np.int32)
    pts=np.vstack([pts,[[ex,ey]]]).astype(np.int32)
    hull=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(hull,cv2.convexHull(pts),1); hull=hull.astype(bool)
    hull=nd.binary_opening(hull,iterations=14)|(hull&~near)
    out[U&near&~hull]=bgc; U=U&(hull|~near); F=F&(hull|~near)
    out[U]=Ui[U]; out[edge(U)&~cutU]=D
    UU.append(U)
    joint=hull&~U&~F
    out[joint]=B
    out[F]=Fi[F]; out[edge(F)&~cutF]=D
    ring=edge(U|F|hull)&nd.binary_dilation(joint,iterations=14)
    out[ring]=D
    Mx=U|F|hull; nr=(xx-ex)**2+(yy-ey)**2<170**2
    Ms=cv2.GaussianBlur(Mx.astype(np.float32),(0,0),26)>0.5
    Ms=np.where(nr,Ms,Mx)
    out[Ms&~Mx]=S; out[Mx&~Ms]=bgc
    out[edge(Ms)&nr]=D
sideband=nd.binary_dilation((armL|armR)&below,iterations=30)|nd.binary_dilation(band,iterations=20)
tf=cv2.GaussianBlur(torso.astype(np.float32),(0,0),26)>0.5
tsm=np.where(sideband,tf,torso)
for armpit,U_ in ((AP[0],UU[0]),(AP[1],UU[1])):
    ax,ay=armpit; near=(xx-ax)**2+(yy-ay)**2<110**2
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)); hull=(cv2.morphologyEx((tsm|U_).astype(np.uint8),cv2.MORPH_CLOSE,k)>0)&near
    pit=hull&~tsm&~U_
    out[pit]=B; out[pit&(yy>ay)]=S
    allm=tsm|U_|hull
    out[edge(allm)&near&~nd.binary_erosion(near,iterations=40)]=D
    out[edge(allm)&nd.binary_dilation(pit,iterations=12)]=D
out[tsm&~torso]=B
out[torso&tsm]=im[torso&tsm]
out[torso&~tsm]=bgc
torso=tsm
cutT=edge(torso)&sideband
out[cutT]=D
fg=np.any(np.abs(out.astype(int)-bgc.astype(int))>12,axis=2)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
cl=cv2.morphologyEx(fg.astype(np.uint8),cv2.MORPH_CLOSE,k)>0
for cx,cy in ((X(255),Y(935)),(X(1160),Y(935))):
    nr=(xx-cx)**2+(yy-cy)**2<160**2
    out[cl&~fg&nr]=D; fg|=cl&nr
lab,n=nd.label(fg); sz=nd.sum(fg,lab,range(1,n+1)); small=np.isin(lab,np.where(sz<40000)[0]+1); out[small]=bgc
ys,xs=np.where(fg&~small)
out=out[max(0,ys.min()-40):ys.max()+40, max(0,xs.min()-60):xs.max()+60]
cv2.imwrite(sys.argv[3],out)
