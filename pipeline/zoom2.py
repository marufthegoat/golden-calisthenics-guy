# Zoom bubble: magnified view of part of the full-res render, with pointer, ring, shadow and a label pill.
# zoom2.py thumb.png render.png alpha_src.png out.png cx cy R  sx sy sr  tx ty  "LABEL"
import sys,os,math,cv2,numpy as np,cairocffi as cairo
th=cv2.imread(sys.argv[1]); src=cv2.imread(sys.argv[2]); asrc=cv2.imread(sys.argv[3]); out=sys.argv[4]
cx,cy,R,sx,sy,sr,tx,ty=map(int,sys.argv[5:13]); label=sys.argv[13] if len(sys.argv)>13 else ''
crop=cv2.resize(src[sy-sr:sy+sr,sx-sr:sx+sr],(2*R,2*R),interpolation=cv2.INTER_AREA)
ac=cv2.resize(asrc[sy-sr:sy+sr,sx-sr:sx+sr],(2*R,2*R),interpolation=cv2.INTER_AREA).astype(int)
al=np.clip((np.abs(ac-asrc[3,3].astype(int)).sum(2)-12)/30,0,1)[...,None]
if os.environ.get('MASK'):
    mk=cv2.imread(os.environ['MASK'],0)[sy-sr:sy+sr,sx-sr:sx+sr]; mk=cv2.resize(mk,(2*R,2*R),interpolation=cv2.INTER_AREA)
    al=np.minimum(al,cv2.GaussianBlur(mk,(5,5),0)[...,None]/255.0)
yy,xx=np.mgrid[0:2*R,0:2*R]; r=np.sqrt((xx-R)**2+(yy-R)**2); t=np.clip(r/R,0,1)[...,None]
inner=np.array([int(v) for v in os.environ.get('ZBG','58,56,54').split(',')],np.float32)
bgz=inner*(1-0.55*t**2)
cz=(crop*al+bgz*(1-al))
H,W=th.shape[:2]
def surf(img):
    buf=bytearray(np.ascontiguousarray(cv2.cvtColor(img,cv2.COLOR_BGR2BGRA)).tobytes())
    return buf,cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H)
# 1) shadow + pointer wedge under the bubble
buf,s=surf(th); c=cairo.Context(s)
c.arc(cx+6,cy+14,R+10,0,2*math.pi); c.set_source_rgba(0,0,0,0.55); c.fill()
ang=math.atan2(ty-cy,tx-cx); sp=float(os.environ.get('WEDGE','0.42'))
def wedge():
    c.move_to(tx,ty); c.line_to(cx+R*math.cos(ang+sp),cy+R*math.sin(ang+sp)); c.line_to(cx+R*math.cos(ang-sp),cy+R*math.sin(ang-sp)); c.close_path()
wedge(); c.set_source_rgba(1,1,1,0.18); c.fill_preserve(); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(0,0,0); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(4); c.stroke()
c.arc(tx,ty,13,0,2*math.pi); c.set_source_rgb(0,0,0); c.fill(); c.arc(tx,ty,8,0,2*math.pi); c.set_source_rgb(1,1,1); c.fill()
s.flush(); img=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR).copy()
# 2) bubble contents
reg=img[cy-R:cy+R,cx-R:cx+R]; m=r<=R; reg[m]=cz[m].astype(np.uint8)
# 3) ring + label
buf,s=surf(img); c=cairo.Context(s)
c.arc(cx,cy,R,0,2*math.pi); c.set_source_rgb(0,0,0); c.set_line_width(18); c.stroke()
c.arc(cx,cy,R,0,2*math.pi); c.set_source_rgb(1,1,1); c.set_line_width(9); c.stroke()
if label:
    fs=float(os.environ.get('LFS','58')); c.select_font_face(os.environ.get('LFONT','Anton')); c.set_font_size(fs)
    c.set_font_matrix(cairo.Matrix(fs,0,-0.10*fs,fs,0,0))
    e=c.text_extents(label); pw,ph=e[2]+46,fs*1.05; ly=cy+R*float(os.environ.get('LPOS','0.78'))
    c.save(); c.translate(cx,ly); c.rotate(math.radians(float(os.environ.get('LROT','-4'))))
    c.rectangle(-pw/2+6,-ph/2+10,pw,ph); c.set_source_rgba(0,0,0,0.6); c.fill()
    c.rectangle(-pw/2,-ph/2,pw,ph); c.set_source_rgb(0,0,0); c.set_line_width(12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    col=[float(v) for v in os.environ.get('LCOL','0.89,0.11,0.11').split(',')]; c.set_source_rgb(*col); c.fill()
    c.move_to(-e[2]/2-e[0],-e[1]-e[3]/2); c.text_path(label); c.set_source_rgb(1,1,1); c.fill()
    c.restore()
s.flush(); cv2.imwrite(out,cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)); print('ok')
