# Recolour a finished gold render to anime skin tone by mapping each pixel along the gold shading ramp
# onto the same position of a skin ramp. Usage: skinswap.py in.png out.png [gold_final.png cut.png]
import sys,cv2,numpy as np
src,out=sys.argv[1],sys.argv[2]
im=cv2.imread(src).astype(np.float32)[...,::-1]
G=np.array([[0,0,0],[122,76,7],[179,120,18],[230,173,36],[248,214,94],[250,244,165]],np.float32)
S=np.array([[0,0,0],[163,96,76],[218,150,118],[246,198,163],[255,226,201],[255,245,234]],np.float32)
if len(sys.argv)>4:   # keep the anatomy window (where the cutaway differs from the gold pass)
    g=cv2.imread(sys.argv[3]).astype(int); c=cv2.imread(sys.argv[4]).astype(int)
    keep=(np.abs(c-g).sum(2)>30)
else: keep=np.zeros(im.shape[:2],bool)
P=im.reshape(-1,3); best=np.full(len(P),1e9,np.float32); seg=np.zeros(len(P),np.int32); tt=np.zeros(len(P),np.float32)
for i in range(len(G)-1):
    a,b=G[i],G[i+1]; d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); dist=np.linalg.norm(P-(a+t[:,None]*d),axis=1)
    w=dist<best; best[w]=dist[w]; seg[w]=i; tt[w]=t[w]
lum=P.mean(1)
bgc=im[3,3]; notbg=np.abs(P-bgc).sum(1)>24
chroma=P.max(1)-P.min(1); warm=(P[:,0]>=P[:,1])&(P[:,1]>=P[:,2]-4)
m=notbg&(best<70)&(lum>34)&warm&((chroma>45)|(lum>170)|((chroma>18)&(lum>90)))
k=keep.reshape(-1); m&=(~k)|((best<48)&(chroma>100))
res=S[seg]+tt[:,None]*(S[seg+1]-S[seg])
# keep the small off-ramp residual so texture/antialiasing survives
proj=G[seg]+tt[:,None]*(G[seg+1]-G[seg]); res=np.clip(res+0.5*(P-proj).mean(1,keepdims=True),0,255)
P2=P.copy(); P2[m]=res[m]
cv2.imwrite(out,P2.reshape(im.shape)[...,::-1].astype(np.uint8)); print('recoloured px',int(m.sum()))
