import cairocffi as cairo, cv2, numpy as np, sys
W,H=1280,720
def load_fig(f,cropy=(0,1450)):
    im=cv2.imread(f); bg=np.array([230,239,244])
    a=(np.abs(im.astype(int)-bg).sum(2)>30).astype(np.uint8)*255
    a=cv2.GaussianBlur(a,(0,0),0.8)
    im=im[cropy[0]:cropy[1]]; a=a[cropy[0]:cropy[1]]
    ys,xs=np.where(a>0); x0,x1=xs.min(),xs.max()
    return np.dstack([im[:,x0:x1+1],a[:,x0:x1+1]])
def put(surf_arr,fig,cx,top,h):
    s=h/fig.shape[0]; f=cv2.resize(fig,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    fh,fw=f.shape[:2]; x0=int(cx-fw/2); y0=top
    x0c,y0c=max(0,x0),max(0,y0); x1c,y1c=min(W,x0+fw),min(H,y0+fh)
    sub=f[y0c-y0:y1c-y0,x0c-x0:x1c-x0]; al=sub[...,3:4]/255.0
    reg=surf_arr[y0c:y1c,x0c:x1c,:3].astype(float)
    surf_arr[y0c:y1c,x0c:x1c,:3]=(sub[...,:3]*al+reg*(1-al)).astype(np.uint8)
L=load_fig(sys.argv[1]); R=load_fig(sys.argv[2])
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
# backgrounds: left desaturated dark red, right deep green
c.rectangle(0,0,W/2,H); c.set_source_rgb(0.42,0.12,0.12); c.fill()
c.rectangle(W/2,0,W/2,H); c.set_source_rgb(0.08,0.30,0.16); c.fill()
# soft radial glow behind gold
g=cairo.RadialGradient(W*0.75,H*0.55,20,W*0.75,H*0.55,380); g.add_color_stop_rgba(0,1,0.85,0.4,0.55); g.add_color_stop_rgba(1,1,0.85,0.4,0)
c.rectangle(W/2,0,W/2,H); c.set_source(g); c.fill()
surf.flush()
arr=np.ndarray((H,W,4),np.uint8,buffer=surf.get_data())
put(arr,L,W*0.25,70,900); put(arr,R,W*0.75,55,930)
surf.mark_dirty()
c.set_source_rgb(0,0,0); c.set_line_width(10); c.move_to(W/2,0); c.line_to(W/2,H); c.stroke()
c.select_font_face('Anton'); 
def txt(t,x,y,size,col,anchor='c'):
    c.set_font_size(size); e=c.text_extents(t); xx=x-e[2]/2-e[0] if anchor=='c' else x
    c.move_to(xx,y); c.text_path(t); c.set_source_rgb(0,0,0); c.set_line_width(size*0.16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
txt(sys.argv[3],W*0.25,H-40,120,(1,1,1))
txt(sys.argv[4],W*0.75,H-40,120,(1,0.86,0.3))
surf.write_to_png(sys.argv[5])
out=cv2.imread(sys.argv[5]); small=cv2.resize(out,(320,180),interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[5].replace('.png','_phone.png'),small)
