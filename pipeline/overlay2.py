import cv2,numpy as np,cairocffi as cairo,math,sys
src,out=sys.argv[1],sys.argv[2]
img=cv2.imread(src); H,W=img.shape[:2]
rgba=np.ascontiguousarray(cv2.cvtColor(img,cv2.COLOR_BGR2BGRA)); buf=bytearray(rgba.tobytes())
s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.select_font_face('Anton')
def word(t,x,y,size):
    c.set_font_size(size); c.move_to(x+8,y+10); c.text_path(t); c.set_source_rgba(0,0,0,0.35); c.fill()
    c.move_to(x,y); c.text_path(t); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(0,0,0); c.set_line_width(size*0.15); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill()
def drop(x,y,r,ang=0.0):
    c.save(); c.translate(x,y); c.rotate(ang)
    c.move_to(0,-r*2.1); c.curve_to(r*0.5,-r*1.1,r,-r*0.3,r,r*0.25); c.arc(0,r*0.25,r,0,math.pi); c.curve_to(-r,-r*0.3,-r*0.5,-r*1.1,0,-r*2.1); c.close_path()
    c.set_source_rgb(0.62,0.86,1.0); c.fill_preserve(); c.set_source_rgb(0.05,0.08,0.12); c.set_line_width(max(2.5,r*0.28)); c.stroke()
    c.arc(-r*0.35,r*0.05,r*0.28,0,2*math.pi); c.set_source_rgb(1,1,1); c.fill(); c.restore()
S=float(sys.argv[3])
word("won't",int(sys.argv[4]),int(sys.argv[5]),S)
word("grow.",int(sys.argv[6]),int(sys.argv[7]),S)
for d in sys.argv[8:]:
    x,y,r,a=map(float,d.split(',')); drop(x,y,r,a)
s.flush()
res=cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR)
cv2.imwrite(out,res); cv2.imwrite(out.replace('.png','_phone.png'),cv2.resize(res,(320,180),interpolation=cv2.INTER_AREA))
