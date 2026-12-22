# Build a thumbnail from layout parameters (json string or file). Wraps compose3 + zoom2.
import sys,json,subprocess,os
P=json.loads(sys.argv[1]); out=sys.argv[2]
s=P.get('s',0.40); hx,hy=P.get('head',(640,160))
px=int(round(hx-1837*s)); py=int(round(hy-(907-470)*s))
def T(x,y): return int(round(x*s+px)),int(round((y-470)*s+py))
env=dict(os.environ,ALPHASRC=P.get('alpha','d_sw_nb.png'),BG=P.get('bg','teal'),SHX='0',SHY='15',SHA='1',SHC=P.get('shc','0.0,0.10,0.13'),GRAD=P.get('grad','0.72,0.90,0.95'),
         OLW=str(P.get('olw',0.17)),FONT='Anton',SLANT=str(P.get('slant',0.10)),FITW=str(P.get('fitw',432)),FLINES='0',
         FX=str(P.get('fx',hx+80)),FY=str(P.get('fy',hy+170)),MARGIN=str(P.get('margin',60)),XOFF=str(P.get('xoff',6)))
for k,v in P.get('env',{}).items(): env[k]=str(v)
src=P.get('src','d_sw_skin_n2.png'); ty=P.get('ty',240)
base='/tmp/_lay_base.png'
subprocess.run(['python3','compose3.py',src,base,'470','3200','0','3200',str(s),str(px),str(py),'192','74',str(ty),'-78',str(ty)],env=env,check=True,stdout=subprocess.DEVNULL)
b=P.get('bubble')
if b:
    tx,ty2=T(*b.get('target',(1575,1680)))
    e2=dict(env,MASK=b.get('mask','win_mask_tight.png'),LFS=str(b.get('lfs',56)),WEDGE=str(b.get('wedge',0.20)),ZBG=b.get('zbg','70,52,14'),LPOS=str(b.get('lpos',0.78)),LROT=str(b.get('lrot',-4)))
    sx,sy=b.get('src',(1595,1680))
    subprocess.run(['python3','zoom2.py',base,src,env['ALPHASRC'],out,str(b['cx']),str(b['cy']),str(b['R']),str(sx),str(sy),str(b.get('sr',205)),str(tx),str(ty2),b.get('label','20 MUSCLES')],env=e2,check=True,stdout=subprocess.DEVNULL)
else:
    import shutil; shutil.copy(base,out)
import cv2,numpy as np
im=cv2.imread(out); cv2.imwrite(out.replace('.png','_phone.png'),cv2.resize(im,(320,180),interpolation=cv2.INTER_AREA))
print(out,'px',px,'py',py,'forearm(near)',T(1862,1890),'forearm(far)',T(1575,1680),'head',T(1837,907))
