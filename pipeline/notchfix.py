# Smooth a boxy notch in the silhouette inside a box: close the outline, fill with local skin, and
# write a matching alpha source. notchfix.py img.png alpha_src.png out.png out_alpha.png x0 y0 x1 y1 [r]
import sys,cv2,numpy as np
img=cv2.imread(sys.argv[1]); A=cv2.imread(sys.argv[2]); out,outa=sys.argv[3],sys.argv[4]
x0,y0,x1,y1=map(int,sys.argv[5:9]); r=int(sys.argv[9]) if len(sys.argv)>9 else 30
al=(np.abs(A.astype(int)-A[3,3].astype(int)).sum(2)>40).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(al,connectivity=8)
al=np.isin(lab,[i for i in range(1,n) if st[i,4]>20000]).astype(np.uint8)   # ignore falling drops
# fill holes so sweat highlights count as body
ff=(1-al).copy(); h,w=ff.shape; msk=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,msk,(0,0),2); orig=(ff!=2).astype(np.uint8)
R=np.zeros_like(orig); R[y0:y1,x0:x1]=1
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
new=orig|(cv2.morphologyEx(orig,cv2.MORPH_CLOSE,k)&R)
added=(new&(1-orig)).astype(bool)
dn=cv2.distanceTransform(new,cv2.DIST_L2,5)
f=img.astype(int); ink=(f.mean(2)<70)&((f.max(2)-f.min(2))<45)
Rb=R.astype(bool)
oldline=Rb&ink&(dn>16)                     # old outline/stub ink now inside the body
skinpx=Rb&orig.astype(bool)&~ink&(dn>20)&(f.mean(2)<235)
fill=np.median(img[skinpx],axis=0)
M=added|cv2.dilate(oldline.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
res=img.copy(); res[M]=fill
# soften the fill edge into the surrounding skin
blur=cv2.GaussianBlur(res,(9,9),0); edge=cv2.dilate(M.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)&~M&Rb&~ink&orig.astype(bool)
res[edge]=((res[edge].astype(int)+blur[edge].astype(int))//2).astype(np.uint8)
A2=A.copy(); A2[added]=fill
cv2.imwrite(out,res); cv2.imwrite(outa,A2); print('added',int(added.sum()),'old ink',int(oldline.sum()),'fill',fill)
