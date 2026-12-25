# jaw and chin reshape, on the head at rest (metres). Wide enough chin with two corners, jaw still tapers.
import numpy as np
S=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def reshape(V,canon,A):
    x,y,z=V.T; hd=(canon[:,2]>1.47)&(np.abs(x)<.10)&(y<.03)&(z>1.572)
    b=S((z-1.588)/.022); back=(1-b)*S((-.038-y)/.03)+b*S((.012-y)/.05)          # low down only the chin moves, the throat stays
    k=np.interp(z,[1.572,1.588,1.600,1.613,1.626,1.640,1.656],[.68,.68,.58,.35,.21,.10,0.])*back*S((z-1.572)/.010)*hd
    a=np.abs(x); lim=.054; d=np.minimum(a*k,np.maximum(lim-a,0)*.55)*np.sign(x)
    for _ in range(40): d=.4*d+.6*(A@d)                                             # no crease where the change ends
    up=.013*S((1.668-z)/.066)*S((.02-y)/.075)*S((z-1.560)/.016)*(np.abs(x)<.10)*(canon[:,2]>1.46)      # shorter lower face
    for _ in range(40): up=.4*up+.6*(A@up)
    V=V.copy(); V[:,0]+=d*1.08; V[:,2]+=up; return V
def shape(r): return reshape(r.V,r.canon,r.A)
