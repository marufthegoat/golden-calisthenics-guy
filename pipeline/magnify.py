import cv2,numpy as np,cairocffi as cairo,sys
base=cv2.imread(sys.argv[1]); src=cv2.imread(sys.argv[2]); out=sys.argv[3]
cx,cy,R=map(int,sys.argv[4:7])          # circle on thumbnail
sx,sy,sr=map(int,sys.argv[7:10])        # source center & radius in render
tx,ty=map(int,sys.argv[10:12])          # target point on thumbnail (forearm)
crop=src[sy-sr:sy+sr,sx-sr:sx+sr]; crop=cv2.resize(crop,(2*R,2*R),interpolation=cv2.INTER_AREA)
# dark background behind the zoomed area instead of beige
bgc=src[3,3].astype(int); dd=np.abs(crop.astype(int)-bgc).sum(2)
yy,xx=np.mgrid[0:2*R,0:2*R]; r=np.sqrt((xx-R)**2+(yy-R)**2)
bgz=np.zeros_like(crop,np.float32); t=np.clip(r/R,0,1)[...,None]
import os
if os.environ.get('FLATBG'): bgz[:]=np.array([float(v) for v in os.environ['FLATBG'].split(',')],np.float32)
else: bgz[:]=np.array([70,58,26],np.float32)*(1-t)+np.array([22,16,10],np.float32)*t
al=np.clip((dd-12)/30,0,1)[...,None]
cz=(crop*al+bgz*(1-al)).astype(np.uint8)
res=base.copy(); m=(r<=R)
y0,x0=cy-R,cx-R
reg=res[y0:y0+2*R,x0:x0+2*R]; reg[m]=cz[m]
rgba=np.ascontiguousarray(cv2.cvtColor(res,cv2.COLOR_BGR2BGRA)); buf=bytearray(rgba.tobytes()); H,W=res.shape[:2]
s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
# pointer wedge from circle to forearm
import math
ang=math.atan2(ty-cy,tx-cx); sp=0.32
c.move_to(tx,ty); c.line_to(cx+R*math.cos(ang+sp),cy+R*math.sin(ang+sp)); c.line_to(cx+R*math.cos(ang-sp),cy+R*math.sin(ang-sp)); c.close_path()
c.set_source_rgba(1,1,1,0.25); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(9); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(4); c.stroke()
c.arc(tx,ty,12,0,2*math.pi); c.set_source_rgb(0,0,0); c.fill(); c.arc(tx,ty,8,0,2*math.pi); c.set_source_rgb(1,1,1); c.fill()
c.arc(cx,cy,R,0,2*math.pi); c.set_source_rgb(0,0,0); c.set_line_width(16); c.stroke()
c.arc(cx,cy,R,0,2*math.pi); c.set_source_rgb(1,1,1); c.set_line_width(8); c.stroke()
s.flush()
cv2.imwrite(out,cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,W,4),cv2.COLOR_BGRA2BGR))
