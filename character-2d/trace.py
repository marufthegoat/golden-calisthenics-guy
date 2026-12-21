import cv2, numpy as np
from scipy import ndimage as nd
S=4
im=cv2.imread('src.png').astype(np.int16)
b,g,r=im[...,0],im[...,1],im[...,2]
red=(r>150)&(g<150)&(b<150)
dark=(r<90)&(g<90)&(b<90)
body=nd.binary_closing(red|(dark&nd.binary_dilation(red,iterations=3)),iterations=2)
body=nd.binary_fill_holes(body)
lab,n=nd.label(body); sizes=nd.sum(body,lab,range(1,n+1)); body=lab==(np.argmax(sizes)+1)
def up(m,blur=5):
    x=cv2.resize(m.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    x=cv2.GaussianBlur(x,(0,0),blur*0.6)
    return x>0.5
B=up(body,6)
lines=dark&nd.binary_dilation(body,iterations=2)
L=up(lines,2.2)
# drop tiny hatch fragments
lab,n=nd.label(L); sz=nd.sum(L,lab,range(1,n+1))
L=np.isin(lab,np.where(sz>=900)[0]+1)
# regions between lines -> per-muscle shading
reg=B&~nd.binary_dilation(L,iterations=1)
lab,n=nd.label(reg)
def sh(m,dx,dy):
    o=np.zeros_like(m); h,w=m.shape
    o[max(0,-dy):h-max(0,dy), max(0,-dx):w-max(0,dx)] = m[max(0,dy):h-max(0,-dy) if dy<0 else h, max(0,dx):w if dx>=0 else w+dx][:h-abs(dy),:w-abs(dx)] if False else 0
    return o
def shift(m,dx,dy):
    return np.roll(np.roll(m,dy,0),dx,1)
shadow=reg & ~shift(reg,-14,-10)   # lower-right edges of each region
deep=reg & ~shift(reg,-5,-4)
hi=reg & ~shift(reg,7,6) & ~shadow
# global silhouette shadow on right side for volume
h,w=B.shape
base=np.array([193,207,124][::-1]) # BGR of #7CCFC1 -> (124,207,193)
col=lambda hx: np.array([int(hx[5:7],16),int(hx[3:5],16),int(hx[1:3],16)],np.uint8)
out=np.full((h,w,3),col('#F4EFE6'),np.uint8)
out[B]=col('#7CCFC1')
out[shadow]=col('#4FA595')
out[deep&shadow]=col('#357C70')
out[hi]=col('#B5EBE1')
# outline: silhouette thick + interior lines
edge=B & ~nd.binary_erosion(B,iterations=7)
out[edge|L]=col('#151515')
cv2.imwrite('t1.png',out)
