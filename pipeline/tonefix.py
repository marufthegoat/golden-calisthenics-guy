# remove small shading specks/thin glints inside body regions (not hair)
import cv2,numpy as np,sys,json,os,shutil
base=sys.argv[1]; K=int(sys.argv[2]) if len(sys.argv)>2 else 7
raw=base+'_raw.png'
if not (os.path.exists(raw) and os.path.getmtime(raw)>=os.path.getmtime(base+'.png')): shutil.copy2(base+'.png',raw); os.utime(raw,None)
img=cv2.imread(raw); idm=cv2.imread(base+'_id.png').astype(np.int32)
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
fg=key!=key[0,0]
hair=np.zeros_like(fg)
if os.path.exists(base+'_ids.json'):
    ids=json.load(open(base+'_ids.json')); hair=np.isin(key,[i+1 for i,n in enumerate(ids) if str(n).startswith('Hair')])
out=img.copy()
for k in (K,K+2):
    out=cv2.medianBlur(out,k)
m=fg&~cv2.dilate(hair.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
m&=cv2.erode(fg.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
res=img.copy(); res[m]=out[m]
cv2.imwrite(base+'.png',res)
