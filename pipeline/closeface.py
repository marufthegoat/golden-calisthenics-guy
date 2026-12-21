import cv2, numpy as np, sys
im=cv2.imread(sys.argv[1]); m=np.zeros(im.shape[:2],np.uint8)
for (cx,cy,ax,ay) in [(565,214,36,19),(636,214,36,19),(601,305,40,22),(600,262,16,20)]:
    cv2.ellipse(m,(cx,cy),(ax,ay),0,0,360,255,-1)
out=cv2.inpaint(im,m,15,cv2.INPAINT_TELEA)
# requantize patch to body palette so it keeps the cel look
pal=np.array([[0,0,0],[5,4,4],[10,8,8],[17,15,14],[26,23,22],[42,36,34],[64,57,54]],np.float32)
p=out[m>0].astype(np.float32); d=((p[:,None,:]-pal[None])**2).sum(-1); out[m>0]=pal[d.argmin(1)].astype(np.uint8)
out=cv2.medianBlur(out,5) if False else out
cv2.imwrite(sys.argv[2],out)
