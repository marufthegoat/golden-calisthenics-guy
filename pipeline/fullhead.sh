full(){ # name view backlightY
source rawhead.sh; rh $1 $2 $3 ",'sl':1.0,'bl':0.85,'cap':1.04,'n':80"
python3 hairlines.py $1 $1.png /dev/null 2>/dev/null; python3 -c "
import cv2,numpy as np,json
ids=json.load(open('$1_ids.json')); a=cv2.medianBlur(cv2.imread('$1_id.png'),3).astype(int)
key=(a[...,2]//8)+((a[...,1]//8)<<5)+((a[...,0]//8)<<10)
np.save('$1_hairmask.npy',np.isin(key,[i+1 for i,n in enumerate(ids) if str(n).startswith('Hair')]))"
if [ $2 = front ]; then CR="0.03 box480:720:700:1060"; else CR="0.1 none"; fi
SMALLA=4000 LW=2 python3 lines2.py $1 $1_all.png $CR 40,40,43 9 0
SMALLA=4000 LW=2 python3 lines2.py $1 $1_none.png $CR 40,40,43 9 480
if [ $2 = front ]; then
 python3 finishface.py $1_all.png $1_none.png $1_ff.png $1_hairmask.npy
 python3 medface.py $1_ff.png $1_md.png 21 $1_hairmask.npy
elif true; then
 python3 -c "
import cv2,numpy as np
A=cv2.imread('$1_all.png').astype(np.float32);B=cv2.imread('$1_none.png').astype(np.float32)
r=np.arange(A.shape[0])[:,None,None];w=np.clip((r-345)/125,0,1);cv2.imwrite('$1_md.png',(B*(1-w)+A*w).astype(np.uint8))"
fi
python3 earfix.py $1_md.png $1_ef.png
python3 hairlines.py $1 $1_ef.png $1_final.png
}
