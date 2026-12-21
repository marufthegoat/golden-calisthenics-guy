import cv2, numpy as np, sys, math
base,lined,out,HR,view=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5]
img=cv2.imread(base+'.png'); L=cv2.imread(lined)
idm=cv2.imread(base+'_id.png').astype(int); key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
fg=(key!=key[0,0])
n=cv2.imread(base+'_n.png').astype(np.float32)/255; n=np.where(n<=0.04045,n/12.92,((n+0.055)/1.055)**2.4)*2-1; n=n[...,::-1].copy()   # RGB = world xyz
h,w=fg.shape
rows=np.arange(h)[:,None]
reg=(fg&(rows<HR+60)).astype(np.float32)
S=float(__import__('os').environ.get('FS','16'))
nb=cv2.GaussianBlur(n*reg[...,None],(0,0),S)/(cv2.GaussianBlur(reg,(0,0),S)[...,None]+1e-6)
nb/=np.linalg.norm(nb,axis=2,keepdims=True)+1e-6
Lv=np.array([-0.45,-0.55 if view=='front' else 0.55,0.70]); Lv/=np.linalg.norm(Lv)
d=nb@Lv
def s2l(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def l2s(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)*255
import os,json
if os.environ.get('PAL'):
    P=json.loads(os.environ['PAL']); tones=np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in P['cols']],np.float32); th=P['pos']
else:
    tones=np.array([[0,0,0],[8,8,10],[22,23,26],[52,54,61]],np.float32); th=[0.0,0.18,0.45,0.86]
idx=np.zeros(d.shape,int)
for i,t in enumerate(th): idx[d>=t]=i
col=s2l(tones[idx])
if os.environ.get('PAL') and P.get('back'):
    L2=np.array(P['back'][0],float); L2/=np.linalg.norm(L2)
    col=col+((nb@L2)>P['back'][1])[...,None]*s2l(np.array([int(P['back'][2][i:i+2],16) for i in (1,3,5)],np.float32))
V=np.array([0,-1,0]) if view=='front' else np.array([0,1,0])
f=1-np.abs(nb@(-V)); f=np.clip(f,0,1)**0.7
RC=[float(x) for x in (sys.argv[6].split(',') if len(sys.argv)>6 else ['61','64','73'])]
rim=(f>0.55)[...,None]*s2l(np.array(RC,np.float32))
col=l2s(col+rim)[...,::-1]   # to BGR
# blend weight: 1 inside head, fades to 0 over 60px below HR
wgt=np.clip((HR+60-rows)/60.0,0,1)*np.ones((1,w)); wgt=wgt*fg
edge=cv2.dilate((~fg).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))>0
# base: shaded image without inner lines in head, lined image elsewhere; fade lines too
res=L.astype(np.float32)
newp=col.astype(np.float32)
mix=np.where(edge[...,None],res,newp*wgt[...,None]+res*(1-wgt[...,None]))
cv2.imwrite(out,mix.astype(np.uint8))
