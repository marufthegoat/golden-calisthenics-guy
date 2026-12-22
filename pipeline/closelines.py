# Close gaps in the ink lines: extend each loose line end along its direction until it meets
# another line or the body's outer edge. closelines.py in.png alpha_src.png base out.png [maxlen]
import sys,json,cv2,numpy as np
from skimage.morphology import skeletonize
src,asrc,base,out=sys.argv[1:5]; L=int(sys.argv[5]) if len(sys.argv)>5 else 70
im=cv2.imread(src); A=cv2.imread(asrc).astype(int); H,W=im.shape[:2]
alpha=(np.abs(A-A[3,3]).sum(2)>40)
idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
bad=[i+1 for i,n in enumerate(ids) if n.startswith('Hair') or n in('HeadMerged','EyeL','EyeR','Shorts','Barbell','BarPlates','BenchPad','BenchFrame') or 'short' in n.lower()]
skin=alpha&(key>0)&~np.isin(key,bad)
skin=cv2.erode(skin.astype(np.uint8),np.ones((5,5),np.uint8))>0
f=im.astype(int); lum=f.mean(2); ch=f.max(2)-f.min(2)
ink=(lum<70)&(ch<45)
inkz=ink&cv2.dilate(skin.astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool)
sk=skeletonize(inkz)
nb=cv2.filter2D(sk.astype(np.uint8),-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_CONSTANT)-sk
ends=np.argwhere(sk&(nb==1))
dt=cv2.distanceTransform(inkz.astype(np.uint8),cv2.DIST_L2,3)
ncomp,lab=cv2.connectedComponents(sk.astype(np.uint8),connectivity=8)
canvas=im.copy(); n=0
for (y,x) in ends:
    if not skin[y,x] and not skin[max(0,y-6):y+7,max(0,x-6):x+7].any(): continue
    # walk back along the skeleton to get the stroke direction
    path=[(y,x)]; seen={(y,x)}; cy,cx=y,x
    for _ in range(18):
        nxt=None
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                p=(cy+dy,cx+dx)
                if (dy or dx) and 0<=p[0]<H and 0<=p[1]<W and sk[p] and p not in seen: nxt=p;break
            if nxt: break
        if not nxt: break
        path.append(nxt); seen.add(nxt); cy,cx=nxt
    if len(path)<10: continue                      # tiny specks: leave
    d=np.array([y-path[-1][0],x-path[-1][1]],float); d/=np.linalg.norm(d)+1e-6
    own=lab[y,x]; hit=None
    for s in range(3,L):
        py,px=int(round(y+d[0]*s)),int(round(x+d[1]*s))
        if not(0<=py<H and 0<=px<W): break
        if not alpha[py,px]: hit=(py,px);break      # reached the body's outer edge
        if ink[py,px] and (lab[py,px]!=own or s>12) and not any(abs(py-a)+abs(px-b)<3 for a,b in path):
            hit=(py,px);break
        if not skin[py,px] and not ink[py,px] and s>6: break   # walked into hair/shorts/props: stop
    if hit is None: continue
    w=max(2.0,2*dt[y,x])
    cv2.line(canvas,(x,y),(hit[1],hit[0]),(8,8,10),int(round(w)),cv2.LINE_AA); n+=1
cv2.imwrite(out,canvas); print('ends',len(ends),'closed',n)
