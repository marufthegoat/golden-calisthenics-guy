import cv2, numpy as np, sys
A=cv2.imread(sys.argv[1]).astype(np.float32); B=cv2.imread(sys.argv[2]).astype(np.float32)
h=A.shape[0]; r=np.arange(h)[:,None,None]
w=np.clip((r-345)/(470-345),0,1)
out=B*(1-w)+A*w
out=out.astype(np.uint8)
m=np.zeros(out.shape[:2],np.uint8)
for (cx,cy,ax,ay) in [(565,214,36,19),(636,214,36,19),(601,300,56,34),(600,262,16,20)]:
    cv2.ellipse(m,(cx,cy),(ax,ay),0,0,360,255,-1)
HM=np.load(sys.argv[4]) if len(sys.argv)>4 else np.zeros(m.shape,bool)
m[HM]=0
out=cv2.inpaint(out,m,18,cv2.INPAINT_TELEA)
pal=np.array([[0,0,0],[5,4,4],[10,8,8],[17,15,14],[26,23,22],[42,36,34],[64,57,54]],np.float32)
p=out[m>0].astype(np.float32); d=((p[:,None,:]-pal[None])**2).sum(-1); out[m>0]=pal[d.argmin(1)].astype(np.uint8)
# kill bright slivers in head area (not the background)
bg=np.array([230,239,244]); hd=out[:400].astype(int)
HM4=HM[:400]
isbg=np.abs(hd-bg).sum(2)<30; bright=(hd.mean(2)>66)&~isbg&~HM4
hd[bright]=[42,36,34]; out[:400]=hd.astype(np.uint8)
cv2.imwrite(sys.argv[3],out)
