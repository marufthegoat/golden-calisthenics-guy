import cv2,numpy as np,cairocffi as cairo,json,sys
src=sys.argv[1] if len(sys.argv)>1 else 'th4'
img=cv2.imread(src+'_final.png'); idm=cv2.imread(src+'_id.png').astype(np.int32)
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
bgc=img[3,3].astype(int)
# alpha: anything not close to the flat beige background (keeps outlines)
d=np.abs(img.astype(int)-bgc).sum(2); a=np.clip((d-12)/30.0,0,1).astype(np.float32)
a=cv2.GaussianBlur(a,(3,3),0)
y0,y1,x0,x1=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
cut=img[y0:y1,x0:x1]; al=a[y0:y1,x0:x1]
W,H=1280,720
# background: dark red radial gradient + vignette
yy,xx=np.mgrid[0:H,0:W]; cx,cy=W*0.38,H*0.62
r=np.sqrt(((xx-cx)/W)**2+((yy-cy)/H)**2)
t=np.clip(r/0.75,0,1)[...,None]
inner=np.array([28,24,150],np.float32); outer=np.array([10,6,40],np.float32)  # BGR
bg=(inner*(1-t)+outer*t)
sc=float(sys.argv[6]); px,py=int(sys.argv[7]),int(sys.argv[8])
cut=cv2.resize(cut,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); al=cv2.resize(al,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
# soft glow behind subject
glow=np.zeros((H,W),np.float32)
h_,w_=al.shape
ya,yb=max(0,py),min(H,py+h_); xa,xb=max(0,px),min(W,px+w_)
sub=al[ya-py:yb-py,xa-px:xb-px]
glow[ya:yb,xa:xb]=sub
glow=cv2.GaussianBlur(glow,(0,0),28)*0.55
bg=bg+glow[...,None]*np.array([60,70,200],np.float32)
out=bg.copy()
out[ya:yb,xa:xb]=out[ya:yb,xa:xb]*(1-sub[...,None])+cut[ya-py:yb-py,xa-px:xb-px].astype(np.float32)*sub[...,None]
out=np.clip(out,0,255).astype(np.uint8)
# text with cairo
rgb=cv2.cvtColor(out,cv2.COLOR_BGR2BGRA)
rgb=np.ascontiguousarray(rgb); buf=bytearray(rgb.tobytes()); surf=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H)
c=cairo.Context(surf); c.select_font_face('Anton')
def word(txt,x,y,size,fill,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.set_font_size(size)
    c.move_to(0,0); c.text_path(txt)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(0,0,0); c.set_line_width(size*0.16); c.stroke_preserve()
    c.set_source_rgb(*fill); c.fill(); c.restore()
    c.set_font_size(size); return c.text_extents(txt)
S=float(sys.argv[9]) if len(sys.argv)>9 else 150
TX,TY=int(sys.argv[10]),int(sys.argv[11])
word("WON'T",TX,TY,S,(1,1,1),-0.05)
word("GROW?",TX+int(S*0.12),TY+int(S*1.0),S,(1,0.86,0.1),-0.05)
surf.flush()
res=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)
cv2.imwrite('Thumbnail_forearms_wont_grow.png',res)
cv2.imwrite('Thumbnail_forearms_phone.png',cv2.resize(res,(320,180),interpolation=cv2.INTER_AREA))
