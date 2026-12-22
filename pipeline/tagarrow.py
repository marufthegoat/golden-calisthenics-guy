# Red label tag + bold curved arrow pointing at a target. tagarrow.py in.png out.png tagx tagy label  ax ay  bx by  cx cy  tx ty
# (tagx,tagy)=tag centre; arrow is a quadratic curve from (ax,ay) via control (cx,cy) to target (tx,ty)
import sys,os,math,cv2,numpy as np,cairocffi as cairo
im=cv2.imread(sys.argv[1]); out=sys.argv[2]; tgx,tgy=float(sys.argv[3]),float(sys.argv[4]); label=sys.argv[5]
ax,ay,cx,cy,tx,ty=map(float,sys.argv[6:12])
H,W=im.shape[:2]; buf=bytearray(np.ascontiguousarray(cv2.cvtColor(im,cv2.COLOR_BGR2BGRA)).tobytes())
s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
AW=float(os.environ.get('AW','14')); HL=float(os.environ.get('HL','46')); HW=float(os.environ.get('HW','30'))
acol=[float(v) for v in os.environ.get('ACOL','1,1,1').split(',')]
# arrow shaft ends where the head starts
dx,dy=tx-cx,ty-cy; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
bx,by=tx-ux*HL*0.85,ty-uy*HL*0.85
def shaft():
    c.move_to(ax,ay); c.curve_to(ax+(cx-ax)*2/3,ay+(cy-ay)*2/3,bx+(cx-bx)*2/3,by+(cy-by)*2/3,bx,by)
def head():
    px,py=-uy,ux
    c.move_to(tx,ty); c.line_to(tx-ux*HL+px*HW,ty-uy*HL+py*HW); c.line_to(tx-ux*HL*0.72,ty-uy*HL*0.72); c.line_to(tx-ux*HL-px*HW,ty-uy*HL-py*HW); c.close_path()
c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
# drop shadow
c.save(); c.translate(5,8); shaft(); c.set_source_rgba(0,0,0,0.45); c.set_line_width(AW+10); c.stroke(); head(); c.fill(); c.restore()
shaft(); c.set_source_rgb(0,0,0); c.set_line_width(AW+11); c.stroke()
head(); c.set_line_width(11); c.stroke_preserve(); c.fill()
shaft(); c.set_source_rgb(*acol); c.set_line_width(AW); c.stroke()
head(); c.fill()
# tag
fs=float(os.environ.get('LFS','60')); c.select_font_face(os.environ.get('LFONT','Anton')); c.set_font_size(fs); c.set_font_matrix(cairo.Matrix(fs,0,-0.10*fs,fs,0,0))
e=c.text_extents(label); pw,ph=e[2]+50,fs*1.08
c.save(); c.translate(tgx,tgy); c.rotate(math.radians(float(os.environ.get('LROT','-4'))))
c.rectangle(-pw/2+7,-ph/2+11,pw,ph); c.set_source_rgba(0,0,0,0.55); c.fill()
c.rectangle(-pw/2,-ph/2,pw,ph); c.set_source_rgb(0,0,0); c.set_line_width(12); c.stroke_preserve()
c.set_source_rgb(*[float(v) for v in os.environ.get('LCOL','0.89,0.11,0.11').split(',')]); c.fill()
c.move_to(-e[2]/2-e[0],-e[1]-e[3]/2); c.text_path(label); c.set_source_rgb(1,1,1); c.fill()
c.restore(); s.flush()
cv2.imwrite(out,cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)); print('tag width',round(pw),'height',round(ph))
