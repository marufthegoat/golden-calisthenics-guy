# curved, tapered arrow from the words to the forearm.  python3 arrow.py in.png out.png
import sys,cv2,numpy as np,cairocffi as cairo
a=cv2.imread(sys.argv[1]); H,W=a.shape[:2]; Z=3
SEG=[[(1090,192),(1086,345),(990,372),(996,560)]]; TIP=np.array((998,598.))      # one smooth sweep with a slight twist
bz=lambda P,t:(1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
u=np.linspace(0,1,250)[:,None]; C=np.concatenate([bz(np.array(q,float),u)[:-1] for q in SEG]+[np.array([SEG[-1][-1]],float)]); P=[None]*3+[C[-1]]
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; t=(L/L[-1])[:,None]
T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); w=np.interp(t[:,0]**.85,[0,1],[5.5,7])[:,None]
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*Z,H*Z); c=cairo.Context(s); c.scale(Z,Z); c.set_source_rgba(16/255,20/255,24/255,1); c.set_line_join(1)
def path(Q): c.move_to(*Q[0]); [c.line_to(*q) for q in Q[1:]]; c.close_path()
path(np.concatenate([C-N*w,(C+N*w)[::-1]])); c.fill(); c.arc(*C[0],5.5,0,7); c.fill()
d=(TIP-P[3])/np.linalg.norm(TIP-P[3]); n=np.array([-d[1],d[0]]); B=TIP-d*54                    # head: swept-back barbs, softly rounded
q=[TIP,B+n*27-d*4,B+d*11,B-n*27-d*4]; c.move_to(*q[0]); m=lambda u,v,k,o:(u+v)/2+n*k*o
for u,v,o in((q[0],q[1],-4),(q[1],q[2],0),(q[2],q[3],0),(q[3],q[0],4)): k=(u+v)/2+n*o; c.curve_to(*(u+(k-u)*2/3),*(v+(k-v)*2/3),*v)
c.close_path(); c.set_line_width(6); c.fill_preserve(); c.stroke()
A=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H*Z,W*Z,4)[...,3]; A=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.
cv2.imwrite(sys.argv[2],(a*(1-A)+np.array([24,20,16.])*A+.5).astype(np.uint8))
