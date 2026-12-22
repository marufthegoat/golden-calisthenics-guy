# Make the outer outline hug the body: consistent outline weight + blend the near-white rim band into the skin.
# rimfix.py in.png alpha_src.png base out.png [outline_px] [rim_band_px] [blend]
import sys,json,cv2,numpy as np
src,asrc,base,out=sys.argv[1:5]; OW=int(sys.argv[5]) if len(sys.argv)>5 else 12; RB=int(sys.argv[6]) if len(sys.argv)>6 else 48; BL=float(sys.argv[7]) if len(sys.argv)>7 else 0.8
im=cv2.imread(src).astype(np.float32); A=cv2.imread(asrc).astype(int)
al=(np.abs(A-A[3,3]).sum(2)>40).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(al,connectivity=8)
main=np.isin(lab,[i for i in range(1,n) if st[i,4]>20000]).astype(np.uint8)   # skip falling drops
# fill holes (sweat highlights match the background colour and would look like holes)
inv=(1-main).astype(np.uint8); ff=inv.copy(); h,w_=ff.shape; msk=np.zeros((h+2,w_+2),np.uint8)
for pt in [(0,0),(w_-1,0),(0,h-1),(w_-1,h-1)]:
    if ff[pt[1],pt[0]]==1: cv2.floodFill(ff,msk,pt,2)
main=((ff!=2)).astype(np.uint8)
idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
props=np.isin(key,[ids.index(k)+1 for k in ('Barbell','BarPlates','BenchPad','BenchFrame') if k in ids])
dist=cv2.distanceTransform(main,cv2.DIST_L2,5)
# 1) rim band -> light skin
f=im[...,::-1]; lum=f.mean(2); warm=(f[...,0]>=f[...,1])&(f[...,1]>=f[...,2])
rim=(main>0)&(((dist<RB)&(lum>=229))|((dist<OW+20)&(lum>=221)))&warm&~props
light=np.array([163,198,246],np.float32)   # BGR light skin tone
w=(BL*np.clip(1-(dist-OW)/RB,0.35,1))[...,None]
im=np.where(rim[...,None],im*(1-w)+light*w,im)
# 2) consistent outer outline (antialiased)
ring=np.clip(OW+0.5-dist,0,1); ring[(main==0)|props]=0
ring=cv2.GaussianBlur(ring,(3,3),0)[...,None]
ink=np.array([10,10,10],np.float32); im=im*(1-ring)+ink*ring
cv2.imwrite(out,np.clip(im,0,255).astype(np.uint8)); print('rim px',int(rim.sum()))
