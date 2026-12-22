for v in front 34 side back; do python3 cel5_draw.py /tmp/v5 $v v5_$v.png || exit 1; done
python3 -c "
import cv2,numpy as np
t=[cv2.imread('v5_%s.png'%v)[:,190:1310] for v in ('front','34','side','back')]; s=np.hstack(t); cv2.imwrite('Model_v5_turnaround.png',cv2.resize(s,None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA)); cv2.imwrite('/tmp/s5.png',cv2.resize(s,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))"
