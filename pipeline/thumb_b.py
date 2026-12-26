# forearm thumbnail, version B (split: same pose, only the arm differs). python3 thumb_b.py out.png   (needs rig/cut_s.png, rig/cut_b.png from thumb_a.py)
import cv2,sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s); S=.70; X0,Y0=-155,324; W,H=960,1080
F=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Anton' in l][0]
M=np.float32([[S,0,X0],[0,S,Y0]]); warp=lambda i:cv2.warpAffine(i.astype(np.float32),M,(W,H),flags=cv2.INTER_AREA)
sm,bi=[cv2.imread('rig/cut_%s.png'%k,-1).astype(np.float32) for k in 'sb']; hall=cv2.imread('rig/ts_bg.png').astype(np.float32); Y,X=np.mgrid[0:H,0:W].astype(np.float32)
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32)
def panel(cut,cols,gl,word,dull):
    b=g(hall[:,480:1440],7).mean(2)/235; bg=ramp(cols,np.clip(b,0,1)**.62); v=np.exp(-(np.hypot((X-560)/1.1,Y-620)/430)**2)[...,None]; bg=bg*(1-.6*v)+hx(gl)*.6*v
    a=cut[...,3]/255; f=warp(cut[...,:3]*a[...,None]); a=np.clip(warp(a),0,1)[...,None]
    if dull: l=(f@np.array([.114,.587,.299],np.float32))[...,None]; f=f*.74+l*np.array([1.04,1.,.97],np.float32)*.26; f*=.94
    bg*=1-.30*g(a[...,0],20)[...,None]*(1-a); o=bg*(1-a)+f
    if dull:                                                       # dashed outline of the arm he could have
        big=warp(bi[...,3]/255); big[:,640:]=0; d=g(big,2.0); c,_=cv2.findContours((d>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=len)[:,0]; c=c[(c[:,0]>4)&(c[:,0]<545)]; di=cv2.distanceTransform((a[...,0]<.5).astype(np.uint8),2,5); m=np.zeros((H*2,W*2),np.uint8); s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        for (x,y),q in zip(c,s):
            if q%34<20 and di[y,x]>7: cv2.circle(m,(int(x)*2,int(y)*2),7,255,-1)
        m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.; o=o*(1-m)+255*m
    im=Image.new('L',(W*2,H*2)); dr=ImageDraw.Draw(im); z=100
    while ImageFont.truetype(F,z+4).getlength("WON'T GROW")<W*2-150: z+=4
    ft=ImageFont.truetype(F,z); bb=ft.getbbox(word); dr.text((W-(bb[0]+bb[2])/2,2*46-bb[1]),word,255,font=ft); t=np.array(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    k=lambda r:cv2.getStructuringElement(2,(2*r+1,)*2); ol=cv2.dilate(t,k(9)); ex=np.maximum.reduce([np.roll(ol,(i,i//2),(0,1)) for i in range(0,17,2)]); sh=g(np.roll(ex,14,0),14)[...,None]; o*=1-.40*sh; e_=g(ex,.7)[...,None]; o=o*(1-e_)+hx('#0b1c42')*e_
    ys=np.where(t.max(1)>.5)[0]; gr=np.clip((Y-ys[0])/np.ptp(ys),0,1)[...,None]; o=o*(1-t[...,None])+(255*(1-gr**2.4)+hx('#d3e4fa')*gr**2.4)*t[...,None]; return o
L=panel(sm,[(0,'#3a4656'),(.3,'#526173'),(.6,'#74859a'),(1,'#b9c6d4')],'#8797aa',"WON'T GROW",True)
R=panel(bi,[(0,'#143a7d'),(.3,'#1f59b0'),(.6,'#3f8ae0'),(1,'#d6ecff')],'#6db1f5',"WILL GROW",False)
o=np.hstack([L,R]); o[:,955:965]=hx('#0b1c42'); o=np.clip(o,0,255).astype(np.uint8); cv2.imwrite(sys.argv[1],o); cv2.imwrite(sys.argv[1].replace('.png','_phone.png'),cv2.resize(o,(336,189),interpolation=cv2.INTER_AREA))
