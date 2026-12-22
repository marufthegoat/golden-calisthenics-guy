# Remove short floating ink dashes (not connected to any other line) inside the body.
import sys,json,cv2,numpy as np
src,asrc,base,out=sys.argv[1:5]; MAXA=int(sys.argv[5]) if len(sys.argv)>5 else 2500
im=cv2.imread(src); A=cv2.imread(asrc).astype(int)
al=(np.abs(A-A[3,3]).sum(2)>40).astype(np.uint8)
idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
bad=[i+1 for i,n in enumerate(ids) if n.startswith('Hair') or n in('HeadMerged','EyeL','EyeR','Barbell','BarPlates','BenchPad','BenchFrame') or 'short' in n.lower()]
skin=(key>0)&~np.isin(key,bad)
skin=cv2.erode(skin.astype(np.uint8),np.ones((25,25),np.uint8))>0       # stay well inside the skin
f=im.astype(int); ink=((f.mean(2)<70)&((f.max(2)-f.min(2))<45)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(ink,connectivity=8)
rm=np.zeros(ink.shape,np.uint8); k=0
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a>MAXA or a<30 or y+h>int(__import__("os").environ.get("YMAX","99999")): continue
    comp=lab[y:y+h,x:x+w]==i
    if skin[y:y+h,x:x+w][comp].mean()<0.98: continue   # must lie fully inside skin (not touching outline/other parts)
    rm[y:y+h,x:x+w][comp]=1; k+=1
rm=cv2.dilate(rm,np.ones((5,5),np.uint8))
res=cv2.inpaint(im,rm,7,cv2.INPAINT_TELEA)
cv2.imwrite(out,res); cv2.imwrite('/tmp/stray_mask.png',rm*255); print('removed',k)
