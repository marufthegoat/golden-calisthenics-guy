MANE="'sl':1.0,'cap':1.04,'n':0,'bangs':0,'whorlcover':0,'style':'mane','mass':0.6,'cols':['#010102','#020203','#050608','#0a0b0e','#101217','#181b21','#262a33'],'shine':(0.3,0.6,0.75,'#3b414e'),'rs':0.95,'lvar':(0.6,1.35),'tw':0.45,'lift':0.25,'ntop':24,'nmid':34,'nlow':20,'ls':0.78,'bl':0.6,'tp':1.8,'nb':7"
allm(){
source rawhead.sh
for v in front 34 side back; do
  case $v in back) BY=-0.55;; *) BY=0.55;; esac
  rh $1_$v $v $BY ",$MANE"
  if [ $v = front ]; then CR="0.03 box480:720:700:1060"; else CR="0.1 none"; fi
  SMALLA=4000 LW=2 python3 lines2.py $1_$v $1_${v}L.png $CR 40,40,43 9 0
  STRANDLEN=35 STRANDA=0.75 python3 hairlines.py $1_$v $1_${v}L.png $1_${v}_final.png
done
python3 -c "
import cv2,numpy as np
ims=[cv2.imread('$1_'+v+'_final.png')[0:520,330:870] for v in ['front','34','side','back']]
cv2.imwrite('$1_big.png',cv2.resize(np.hstack(ims),None,fx=0.65,fy=0.65))"
}
