import cv2,numpy as np,cairocffi as cairo,sys
src,y0,y1,x0,x1,sc,px,py,S,TX,TY=sys.argv[1],*map(float,sys.argv[2:])
y0,y1,x0,x1,px,py,TX,TY=map(int,(y0,y1,x0,x1,px,py,TX,TY))
img=cv2.imread(src); bgc=img[3,3].astype(int)
d=np.abs(img.astype(int)-bgc).sum(2); a=np.clip((d-12)/30.0,0,1).astype(np.float32)
nb=(d<=42).astype(np.uint8); n_,lb_=cv2.connectedComponents(nb)
edge_lbls=set(np.unique(np.r_[lb_[0],lb_[-1],lb_[:,0],lb_[:,-1]]).tolist())-{0}
sz_=np.bincount(lb_.ravel()); outside=np.isin(lb_,list(edge_lbls))|((sz_[lb_]>1500)&(lb_>0))
a[~outside]=1.0
cut=img[y0:y1,x0:x1]; al=a[y0:y1,x0:x1]
cut=cv2.resize(cut,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); al=cv2.resize(al,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
W,H=1280,720
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# dark charcoal-teal background with a cool light pool behind the arm
r=np.sqrt(((xx-W*float(__import__("os").environ.get("LX","0.42")))/W)**2+((yy-H*float(__import__("os").environ.get("LY","0.55")))/H*1.2)**2)
t=np.clip(r/0.8,0,1)[...,None]**1.2
bg=np.array([float(v) for v in __import__("os").environ.get("BGC","62,52,22").split(",")],np.float32)*(1-t)+np.array([14,10,6],np.float32)*t   # BGR teal->near black
# subtle diagonal light streaks
st=(np.sin((xx*0.6+yy)*0.018)*0.5+0.5)**8*np.clip(1-r/0.9,0,1)
bg+=st[...,None]*np.array([18,16,6],np.float32)
import os
FB=os.environ.get('FLATBG')
if FB: bg=np.zeros((H,W,3),np.float32)+np.array([float(v) for v in FB.split(',')],np.float32)
h_,w_=al.shape; ya,yb=max(0,py),min(H,py+h_); xa,xb=max(0,px),min(W,px+w_)
A=np.zeros((H,W),np.float32); C=np.zeros((H,W,3),np.float32)
A[ya:yb,xa:xb]=al[ya-py:yb-py,xa-px:xb-px]; C[ya:yb,xa:xb]=cut[ya-py:yb-py,xa-px:xb-px]
# drop shadow + red glow behind subject
sh=cv2.GaussianBlur(A,(0,0),18); shs=cv2.warpAffine(sh,np.float32([[1,0,10],[0,1,14]]),(W,H)); bg=bg*(1-(0.18 if FB else 0.55)*shs[...,None])
gl=cv2.GaussianBlur(A,(0,0),40)
if not FB: bg+=gl[...,None]*np.array([20,25,120],np.float32)*0.9
out=bg*(1-A[...,None])+C*A[...,None]
# cool rim light on upper-left edges
er=cv2.erode((A>0.5).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
edge=np.clip(A-np.roll(np.roll(er,6,0),5,1),0,1)*(A>0.5)
edge=cv2.GaussianBlur(edge,(0,0),1.2)
pass
# vignette
if not FB:
    v=np.clip(1-((xx/W-0.5)**2+(yy/H-0.5)**2)*1.1,0.35,1)[...,None]; out*=v
out=np.clip(out,0,255).astype(np.uint8)
rgba=np.ascontiguousarray(cv2.cvtColor(out,cv2.COLOR_BGR2BGRA)); buf=bytearray(rgba.tobytes())
surf=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf); c.select_font_face('Anton')
def word(txt,x,y,size,fill,rot=-0.06):
    c.save(); c.translate(x,y); c.rotate(rot); c.set_font_size(size)
    for dx,dy,al_ in ((10,12,0.55),):
        c.move_to(dx,dy); c.text_path(txt); c.set_source_rgba(0,0,0,al_); c.fill()
    c.move_to(0,0); c.text_path(txt); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(0,0,0); c.set_line_width(size*0.15); c.stroke_preserve()
    c.set_source_rgb(*fill); c.fill(); c.restore()
import os
if os.environ.get('FLATTXT'):
    T_=os.environ['FLATTXT']; c.set_font_size(S); e_=c.text_extents(T_)
    word(T_,int((W-e_[2])/2-e_[0]) if TX<0 else TX,TY,S,(1,1,1),0.0)
else:
    word("WON'T",TX,TY,S,(1,1,1))
    word("GROW?",TX+int(S*0.10),TY+int(S*1.02),S*1.08,(1,0.84,0.05))
surf.flush()
res=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)
cv2.imwrite('Thumbnail_forearms_wont_grow_v2.png',res)
cv2.imwrite('Thumbnail_forearms_v2_phone.png',cv2.resize(res,(320,180),interpolation=cv2.INTER_AREA))
