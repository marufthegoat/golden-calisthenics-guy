allt(){ # prefix
source rawhead.sh
for v in front 34 side back; do
  case $v in back) BY=-0.55;; *) BY=0.55;; esac
  rh $1_$v $v $BY ",'sl':1.0,'cap':1.04,'n':0,'bangs':0,'style':'messy','mn':230,'mbangs':22,'rs':0.6,'sl':0.72,'bl':0.8,'wisps':0,'azj':60,'cross':0.15,'bendt':(0.12,0.30),'capz':1.15,'liftt':(7,16),'toptip':(0.15,0.4),'crownspikes':0,'csel':(28,46),'csl':(0.10,0.13),'csr':(0.042,0.054),'whorlcover':0,'lifts':(0,7),'gravt':(0.55,0.85),'wv':1.4,'lwv':1.45,'part':0.25,'gravl':(0.55,0.85),'flipz':(0.05,0.18),'trl':0.0,'trt':0.0,'trb':0.0,'bflip':(0.08,0.18),'blv':(0.7,1.3),'bedge':0.3,'bflip2':(0.12,0.24),'bflipz':(0.0,0.06),'tcs':1.15,'tpl':2.2,'tpt':1.6,'tpb':2.0,'tcmax':0.38,'sideburn':0.62,'wmax':0.26"
  if [ $v = front ]; then CR="0.03 box480:720:700:1060"; else CR="0.1 none"; fi
  LGROUP=1 CREASEC=26,26,29 CREASEX=600 SMALLA=4000 LW=2 python3 lines2.py $1_$v $1_${v}L.png $CR 40,40,43 9 0
  python3 hairlines.py $1_$v $1_${v}L.png $1_${v}_final.png
done
python3 -c "
import cv2,numpy as np
ims=[cv2.imread('$1_'+v+'_final.png') for v in ['front','34','side','back']]
cv2.imwrite('$1_heads.png',cv2.resize(np.hstack([i[0:700,250:950] for i in ims]),None,fx=0.55,fy=0.55))
cv2.imwrite('$1_bodies.png',cv2.resize(np.hstack(ims),None,fx=0.25,fy=0.25))"
}
