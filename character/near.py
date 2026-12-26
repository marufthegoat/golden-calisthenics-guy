# cameras placed relative to the forearm: along (0 elbow..1 wrist), side/front/up offsets in metres, and what to look at
import sys
_s=open('shoot.py').read(); _pre=_s[:_s.index("go('.png')")]; _T=eval(sys.argv[1]); import cv2,numpy as np
_o=[]
for _i,(_P,_t,_off,_lk,_C) in enumerate(_T):
    sys.argv=['x','pv%d'%_i,_P,repr(dict(el=0,az=_C.get('az',20)))]; exec(_pre); _e=np.array(pb['Llo'].head[:]); _w=np.array(pb['Lhand'].head[:]); _h=np.array(pb['head'].head[:])+[0,0,.07]
    _a=_e+(_w-_e)*_t; _pos=_a+np.array(_off); _look=_a*(1-_lk)+_h*_lk+np.array(_C.get('lo',(0,0,0))); _d=dict(az=_C.get('az',20),el=0,pos=tuple(float(x) for x in _pos.round(3)),look=tuple(float(x) for x in _look.round(3)),lens=_C['lens'],roll=_C.get('roll',0),res=(960,540)); print('TH',_i,_P,_d)
    sys.argv=['x','pv%d'%_i,_P,repr(_d)]; exec(_pre); sc.cycles.samples=4; go('.png'); _o.append(cv2.imread('pv%d.png'%_i))
while len(_o)%3: _o.append(_o[-1]*0)
cv2.imwrite('/tmp/z.png',np.vstack([np.hstack(_o[k:k+3]) for k in range(0,len(_o),3)]))
