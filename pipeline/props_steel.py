# Lift the near-black plate/bench in a finished render to a steel grey so they separate from a dark background.
import sys,json,cv2,numpy as np
src,base,out=sys.argv[1],sys.argv[2],sys.argv[3]
im=cv2.imread(src).astype(np.float32); idm=cv2.imread(base+'_id.png').astype(int); ids=json.load(open(base+'_ids.json'))
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
def mask(names): return np.isin(key,[ids.index(n)+1 for n in names])
for names,gain,lift,tint in [(['BarPlates'],1.30,20,(5,2,-2)),(['BenchPad'],1.35,20,(5,2,-1)),(['BenchFrame'],1.25,16,(4,2,0))]:
    m=mask(names); m=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    lum=im.mean(2); m&=lum>22            # keep the black ink lines
    v=im[m]; v=v*gain+lift+np.array(tint,np.float32); im[m]=np.clip(v,0,255)
cv2.imwrite(out,im.astype(np.uint8)); print('ok')
