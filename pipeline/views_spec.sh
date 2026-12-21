SPEC="'cap':1.04,'n':0,'bangs':0,'whorlcover':0,'style':'messy','mn':300,'mbangs':26,'rs':0.56,'sl':0.95,'bl':0.78,'mass':0.6,'cols':['#030304','#050608','#0a0b0e','#101217','#171a20','#20232b','#2c3039'],'shine':(0.35,0.6,0.72,'#3d4350'),'wisps':0,'azj':50,'cross':0.12,'bendt':(0.05,0.2),'capz':1.12,'liftt':(4,12),'lifts':(0,2),'gravt':(0.7,1.0),'wv':1.6,'lwv':2.0,'part':0.2,'gravl':(0.75,1.0),'flipz':(0.0,0.08),'trl':0.0,'trt':0.0,'trb':0.0,'bflip':(0.1,0.22),'blv':(0.6,1.4),'bedge':0.45,'bflip2':(0.12,0.28),'bflipz':(0.0,0.05),'tcs':1.2,'tpl':0.0,'tpt':0.0,'tpb':0.0,'tcmax':0.5,'sideburn':1.0,'sbz':0.5,'lowl':0.8,'frontl':0.85,'lowr':1.3,'tipn':[0.45,0.6,0.35,0.2],'gravm':(0.8,1.1),'mz':0.8,'wmax':0.3,'tufts':10,'bfwd':0.28"
alls(){
source rawhead.sh
for v in front 34 side back; do
  case $v in back) BY=-0.55;; *) BY=0.55;; esac
  rh $1_$v $v $BY ",$SPEC"
  if [ $v = front ]; then CR="0.03 box480:720:700:1060"; else CR="0.1 none"; fi
  SMALLA=4000 LW=2 python3 lines2.py $1_$v $1_${v}L.png $CR 40,40,43 9 0
  STRANDLEN=60 STRANDA=0.35 STRANDC=78,72,68 python3 hairlines.py $1_$v $1_${v}L.png $1_${v}_final.png
done
python3 -c "
import cv2,numpy as np
ims=[cv2.imread('$1_'+v+'_final.png')[0:560,330:870] for v in ['front','34','side','back']]
cv2.imwrite('$1_big.png',cv2.resize(np.hstack(ims),None,fx=0.65,fy=0.65))"
}
