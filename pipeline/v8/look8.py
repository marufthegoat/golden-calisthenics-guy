from pose8 import *; import cv2,sys
r=Rig(); r.key(); H=np.load('hand8.npz'); from prev import prev,cyl
def scene(f):
    D=r.mats(f); V=r.skin(D); ms=[(V,r.F,(.8,.6,.45))]
    for S in('.L','.R'):
        M=r.rest['M'+S]; w=r.head['hand'+S]; q=lambda p:(D['hand'+S][:3,:3]@((np.asarray(p)*1.04)@M.T+w).T).T+D['hand'+S][:3,3]; B,u,rb=H['BC'],H['BU'],float(H['RB']); ms.append((*cyl(q(B-.13*u),q(B+.13*u),rb*1.04),(.3,.3,.35)))
        for k in(-1,1): ms.append((*cyl(q(B+k*.066*u),q(B+k*.125*u),.052),(.1,.1,.12)))
    return ms
fs=[1,14,24]; T=[]; data=[scene(f) for f in fs]
prev(data[0],[(50,8),(0,0),(90,0),(50,45)],'/tmp/z1.png',(.05,-.15,1.3),.95); prev(data[1],[(50,8),(0,0),(90,0),(50,45)],'/tmp/z2.png',(.05,-.15,1.3),.95)
cv2.imwrite('/tmp/z.png',np.vstack([cv2.imread('/tmp/z1.png'),cv2.imread('/tmp/z2.png')]))
