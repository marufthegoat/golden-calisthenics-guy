# Replace a badly-shaped stretch of ink line with a smooth cubic curve.
# redrawline.py in.png out.png x0 y0 x1 y1  P0x P0y P1x P1y P2x P2y P3x P3y width [exclude x0,y0,x1,y1]
import sys,cv2,numpy as np,cairocffi as cairo
im=cv2.imread(sys.argv[1]); out=sys.argv[2]
x0,y0,x1,y1=map(int,sys.argv[3:7]); P=[float(v) for v in sys.argv[7:15]]; W=float(sys.argv[15])
f=im.astype(int); ink=((f.mean(2)<75)&((f.max(2)-f.min(2))<50)).astype(np.uint8)
m=np.zeros_like(ink); m[y0:y1,x0:x1]=ink[y0:y1,x0:x1]
for ex in sys.argv[16:]:
    a,b,c,d=map(int,ex.split(',')); m[b:d,a:c]=0
m=cv2.dilate(m,np.ones((5,5),np.uint8))
res=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
H,Wd=res.shape[:2]; buf=bytearray(np.ascontiguousarray(cv2.cvtColor(res,cv2.COLOR_BGR2BGRA)).tobytes())
s=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_ARGB32,Wd,H); c=cairo.Context(s)
c.move_to(P[0],P[1]); c.curve_to(*P[2:8]); c.set_source_rgb(10/255,10/255,12/255); c.set_line_width(W); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
s.flush(); cv2.imwrite(out,cv2.cvtColor(np.frombuffer(bytes(buf),np.uint8).reshape(H,Wd,4),cv2.COLOR_BGRA2BGR)); print('erased',int(m.sum()))
