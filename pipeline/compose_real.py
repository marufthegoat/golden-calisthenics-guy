# Final assembly of the realistic shot. python3 compose_real.py out.png
import cv2,numpy as np,subprocess,os,sys,math,cairocffi as cairo
out=sys.argv[1]; E=os.environ.get
BG=np.array([200,200,60],float); S=3200/960
def flat(f):
    a=cv2.resize(cv2.imread(f,-1),(3200,1800),interpolation=cv2.INTER_CUBIC).astype(float); return a[...,:3],np.clip(a[...,3]/255,0,1)
c,al=flat('R_eg.png'); c2,al2=flat('R_er.png')
def poly(pts):
    m=np.zeros((1800,3200),np.uint8); cv2.fillPoly(m,[(np.array(pts)/1920*3200).astype(np.int32)],1); return m
BM=np.tile(BG,(1800,3200,1)); BM[(poly([(1600,150),(1665,150),(1672,222),(1722,250),(1830,236),(1830,310),(1690,320),(1600,240)])>0)]=(52,132,196)
f1=(c*al[...,None]+BM*(1-al[...,None])).astype(np.uint8)
# heal leftovers (1920 coords)
for pts,r in (([(1738,352),(1760,346),(1784,356),(1786,378),(1764,390),(1740,382)],9),([(1618,176),(1636,182),(1636,222),(1622,222),(1610,198)],7),([(1622,436),(1650,436),(1650,458),(1624,458)],7),([(1700,268),(1752,264),(1758,292),(1712,296)],9),([(1872,790),(1898,790),(1898,848),(1846,850)],9)):
    m=poly(pts); m=m*(al>0.98).astype(np.uint8); f1=cv2.inpaint(f1,m,r,cv2.INPAINT_TELEA)
nap=poly([(1640,205),(1640,262),(1722,275),(1790,266),(1790,236),(1690,216)])>0
n,lab,st,_=cv2.connectedComponentsWithStats((al>0.05).astype(np.uint8)); big=st[1:,4].argmax()+1; al[(lab!=big)&(st[lab,4]<4000)]=0
# smooth the ragged nape silhouette
am=cv2.GaussianBlur(cv2.morphologyEx((al>0.5).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(91,91))).astype(np.float32),(0,0),4); al=np.where(nap,np.clip((am-0.35)/0.3,0,1)*(al>0),al)
cv2.imwrite('/tmp/F_eg.png',f1); cv2.imwrite('/tmp/F_er.png',(c2*al2[...,None]+BG*(1-al2[...,None])).astype(np.uint8))
subprocess.run(['python3','cutaway2.py','/tmp/F_er.png','/tmp/F_eg.png','/tmp/F_cut.png'],env=dict(os.environ,WINBASE='er',MG=E('MG','13'),AMP='6',BW='8',SKC='110,185,240'),check=True)
im=cv2.imread('/tmp/F_cut.png').astype(np.float32)/255
# un-mix the flat colour at the silhouette so there is no fringe
a3=al[...,None]; col=np.where(a3>0.02,(im-(BM/255)*(1-a3))/np.maximum(a3,0.02),im); col=np.clip(col,0,1).astype(np.float32)
# grade: contrast + saturation, extra punch on the red muscle
hsv=cv2.cvtColor(col,cv2.COLOR_BGR2HSV); red=((hsv[...,0]<14)|(hsv[...,0]>345))&(hsv[...,1]>0.55); red=cv2.GaussianBlur(red.astype(np.float32),(0,0),2)
hsv[...,1]=np.clip(hsv[...,1]*1.08,0,1); hsv[...,2]=np.clip(hsv[...,2]*(1+0.30*red),0,1); col=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
col=np.clip(col*1.05,0,1); col=col*(1-0.35)+0.35*(col*col*(3-2*col))
yy,xx=np.mgrid[0:1800,0:3200].astype(np.float32); g=np.exp(-(((xx/S-752)/75)**2+((yy/S-165)/70)**2))[...,None]; sk=np.clip((col[...,2:3]-col[...,0:1])*4,0,1); col=np.clip(col*(1+0.42*g*sk),0,1)
bl=cv2.GaussianBlur(col,(0,0),3); col=np.clip(col+0.45*(col-bl),0,1)
# place on the 1280x720 canvas
z=float(E('Z','1.06')); s=1280/3200*z; tx,ty=float(E('TX','-60')),float(E('TY','-22')); M=np.float32([[s,0,tx],[0,s,ty]])
k=lambda a:cv2.warpAffine(cv2.GaussianBlur(a,(0,0),0.9),M,(1280,720),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
pm=k(col*al[...,None].astype(np.float32)); pa=k(al.astype(np.float32))
def P(x,y): return x/960*3200*s+tx,y/540*1800*s+ty
base=cv2.imread(E('BASE','/tmp/bgtext.png')).astype(np.float32)/255
sh=cv2.GaussianBlur(cv2.warpAffine(pa,np.float32([[1,0,-8],[0,1,10]]),(1280,720)),(0,0),14); base*=(1-0.5*sh)[...,None]
ol=cv2.dilate(np.pad(pa,20,mode='edge'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))[20:-20,20:-20]; ol=cv2.GaussianBlur(ol,(0,0),0.6)[...,None]
im=base*(1-ol)+np.array([.04,.03,.03])*ol; im=im*(1-pa[...,None])+pm; im=(np.clip(im,0,1)*255).astype(np.uint8)
buf=bytearray(np.ascontiguousarray(cv2.cvtColor(im,cv2.COLOR_BGR2BGRA)).tobytes()); sf=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,1280,720); c=cairo.Context(sf); c.set_line_cap(1); c.set_line_join(1)
# shake marks left of both hands
for (hx,hy,r0,n) in ((455,398,40,3),(533,290,30,3)):
    x,y=P(hx,hy)
    for i in range(n):
        r=(r0+i*9)*1.4*z; a=0.30-0.03*i; c.new_sub_path(); c.arc(x,y,r,math.pi-a,math.pi+a); c.set_source_rgb(0,0,0); c.set_line_width(10-i); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(5-i*.7); c.stroke()
# falling sweat
for (x,y,r) in ((722,222,7),(716,252,5)):
    x,y=P(x,y); c.move_to(x,y-r*2.3); c.curve_to(x+r*.4,y-r,x+r,y-r*.4,x+r,y+r*.2); c.arc(x,y+r*.2,r,0,math.pi); c.curve_to(x-r,y-r*.4,x-r*.4,y-r,x,y-r*2.3); c.close_path()
    g=cairo.LinearGradient(x-r,y-r,x+r,y+r); g.add_color_stop_rgba(0,1,1,1,.95); g.add_color_stop_rgba(.5,.72,.86,1,.75); g.add_color_stop_rgba(1,.95,.98,1,.95); c.set_source(g); c.fill_preserve(); c.set_source_rgba(.03,.08,.2,.9); c.set_line_width(2); c.stroke()
# anger mark
x,y=P(*map(float,E('ANG','742,66').split(','))); R=27*z; c.translate(x,y); c.rotate(0.3)
for w,cl in ((R*.62,(.05,0,0)),(R*.34,(.93,.13,.1))):
    for q in range(4):
        c.save(); c.rotate(q*math.pi/2); c.move_to(R*.18,R*.9); c.curve_to(R*.18,R*.35,R*.35,R*.18,R*.9,R*.18); c.restore()
    c.set_source_rgb(*cl); c.set_line_width(w); c.stroke()
sf.flush(); cv2.imwrite(out,cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(720,1280,4),cv2.COLOR_BGRA2BGR))
print('forearm mid',P(740,455),'hand',P(455,398))
