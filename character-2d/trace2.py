import cv2, numpy as np, subprocess
from scipy import ndimage as nd
S=4
im=cv2.imread('src.png').astype(np.int16)
b,g,r=im[...,0],im[...,1],im[...,2]
red=(r>140)&(g<170)&(b<170)&(r-g>40)
dark=(r<100)&(g<100)&(b<100)
cand=red|(dark&nd.binary_dilation(red,iterations=4))
body=nd.binary_closing(cand,iterations=4)
body=nd.binary_fill_holes(body)
lab,n=nd.label(body); sz=nd.sum(body,lab,range(1,n+1)); body=lab==(np.argmax(sz)+1)
body=nd.binary_opening(body,iterations=1)
def up(m,s):
    x=cv2.resize(m.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(x,(0,0),s)
B=up(body,5)>0.5
lines=dark&nd.binary_erosion(body,iterations=2)
Lf=up(lines,2.5)
L=Lf>0.33
lab,n=nd.label(L); sz=nd.sum(L,lab,range(1,n+1))
L=np.isin(lab,np.where(sz>=2500)[0]+1)
reg=B&~nd.binary_dilation(L,iterations=2)
lab,n=nd.label(reg); sz=nd.sum(reg,lab,range(1,n+1))
big=np.isin(lab,np.where(sz>=6000)[0]+1)
sh=lambda m,dx,dy: np.roll(np.roll(m,dy,0),dx,1)
shadow=big & ~sh(big,-16,-12)
shadow=nd.binary_opening(shadow,iterations=3)
hi=big & ~sh(big,9,7) & ~shadow
hi=nd.binary_opening(hi,iterations=3)
# body-level rim shadow on right side
rim=B & ~sh(B,-34,0)
def c(hx): return np.array([int(hx[5:7],16),int(hx[3:5],16),int(hx[1:3],16)],np.uint8)
h,w=B.shape
out=np.full((h,w,3),c('#F4EFE6'),np.uint8)
out[B]=c('#7CCFC1'); out[shadow|rim]=c('#4FA595'); out[hi&~rim]=c('#B5EBE1')
edge=B & ~nd.binary_erosion(B,iterations=9)
out[edge|L]=c('#151515')
cv2.imwrite('t2body.png',out)
