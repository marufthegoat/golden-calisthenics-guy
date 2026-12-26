# painted faces for the thumbnail words: the same muscle as the open forearm, and clean bone
import cv2,numpy as np
W,H=2400,1100; r=np.random.RandomState(3); hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); Y,X=np.mgrid[0:H,0:W].astype(np.float32); s,u=X/W,Y/H
R=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1)
uu=np.clip(u*.74+.24-.22*s+.05*np.sin(s*4.4+.6),0,.999); cuts=np.array([0,.17,.33,.52,.68,.85,1.]); k=np.clip(np.digitize(uu,cuts)-1,0,5); v=(uu-cuts[k])/(cuts[k+1]-cuts[k])*2-1; body=np.sqrt(np.clip(1-v*v,0,1))
N=r.randn(700,90).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=2.4,sigmaY=1.1); N/=N.std(); fib=cv2.remap(N,(s*88).astype(np.float32),(uu*698).astype(np.float32),cv2.INTER_CUBIC)
val=.44+.42*(body-.55)-.20*v+.060*fib+.06*np.sin(k*2.3); o=R([(0,'#4a070b'),(.20,'#8a1015'),(.45,'#cf2420'),(.68,'#ef4130'),(.88,'#f2604a'),(1,'#ff9379')],np.clip(val,0,1)); gap=np.clip((np.abs(v)-.90)/.06,0,1)[...,None]; o=o*(1-gap*.85)+hx('#2a0406')*gap*.85
cv2.imwrite('tx_mus.png',np.clip(o,0,255))
n=cv2.resize(cv2.GaussianBlur(r.randn(110,240).astype(np.float32),(0,0),5),(W,H),interpolation=cv2.INTER_CUBIC); n/=n.std(); o=R([(0,'#cdbca6'),(.35,'#eee3d2'),(.75,'#fbf5ea'),(1,'#ffffff')],np.clip(.90-.55*u**2+.035*n,0,1)); cv2.imwrite('tx_bone.png',np.clip(o,0,255))
