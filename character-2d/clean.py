import cv2, numpy as np, sys
from scipy import ndimage as nd
MIN=int(sys.argv[1]) if len(sys.argv)>1 else 1500
L=cv2.imread('lines.png',0)<140
H,W=L.shape
body=cv2.imread('bodym.png',0)<128
body=nd.binary_fill_holes(body)
L=L&nd.binary_dilation(body,iterations=4)
lab,n=nd.label(L); sz=nd.sum(L,lab,range(1,n+1))
Lk=np.isin(lab,np.where(sz>=MIN)[0]+1)
Lk=nd.binary_dilation(Lk,iterations=1)
np.save('body.npy',body); np.save('lines.npy',Lk)
reg=body&~nd.binary_dilation(Lk,iterations=2)
lab,n=nd.label(reg); sz=nd.sum(reg,lab,range(1,n+1))
big=np.isin(lab,np.where(sz>=4000)[0]+1)
sh=lambda m,dx,dy: np.roll(np.roll(m,dy,0),dx,1)
shadow=nd.binary_opening(big & ~sh(big,-18,-13),iterations=3)
deep=nd.binary_opening(big & ~sh(big,-6,-5),iterations=1)
hi=nd.binary_opening(big & ~sh(big,10,8) & ~shadow,iterations=3)
rim=body & ~sh(body,-40,0)
def c(hx): return np.array([int(hx[5:7],16),int(hx[3:5],16),int(hx[1:3],16)],np.uint8)
out=np.full((H,W,3),c('#F4EFE6'),np.uint8)
out[body]=c('#7CCFC1'); out[shadow|rim]=c('#4FA595'); out[(deep&shadow)]=c('#357C70'); out[hi&~rim]=c('#B5EBE1')
edge=body&~nd.binary_erosion(body,iterations=10)
out[edge|Lk]=c('#151515')
ys,xs=np.where(body); y0,y1,x0,x1=ys.min()-40,ys.max()+40,xs.min()-60,xs.max()+60
out=out[max(0,y0):y1,max(0,x0):x1]
cv2.imwrite(sys.argv[2] if len(sys.argv)>2 else 'c1.png',out)
np.save('crop.npy',np.array([max(0,y0),y1,max(0,x0),x1]))
