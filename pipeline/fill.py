# zoomed-in layout: him bigger, words and arrow in the empty space.  python3 fill.py clean.png out.png A|B     (clean.png = thumb_a.py with COL set to the background colour, so no words)
import sys,glob,subprocess,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
a=cv2.imread(sys.argv[1]); W,H=1920,1080
LAY={'A':dict(win=(212,97,1548),words=[("WON'T",58,772),("GROW",58,936)],fz=172,arrow=[(640,958),(706,976),(762,948),(784,894)],tip=(802,836)),
     'C':dict(tilt=(16,1.48,8,30),words=[("WON'T GROW",62,128)],fz=184,arrow=[(1030,234),(1034,400),(1112,440),(1106,618)],tip=(1104,664)),
     'D':dict(tilt=(16,1.60,-30,22),words=[("WON'T GROW",62,130)],fz=192,arrow=[(925,240),(945,410),(1105,450),(1120,650)],tip=(1125,696)),
     'B':dict(win=(212,97,1548),words=[("WON'T",655,95),("GROW",655,240)],fz=150,arrow=[(905,322),(915,420),(850,440),(868,540)],tip=(882,586))}[sys.argv[3]]
bg=tuple(int(v) for v in a[5,5])
if 'tilt' in LAY:                                                              # (degrees, zoom, x of the fist's left edge, y of the hair top)   needs clean_tall.png
    g_,z,fx,ty=LAY['tilt']; M=cv2.getRotationMatrix2D((900,600),g_,z); q_=lambda x,y:M[:,:2]@np.array([x,y],float)+M[:,2]; M[0,2]+=fx-min(q_(x,y)[0] for x,y in((238,250),(260,300),(330,140))); M[1,2]+=ty-min(q_(x,y)[1] for x,y in((1330,212),(1270,235),(1430,235),(1500,290)))
else: x0,y0,w=LAY['win']; z=W/w; M=np.float32([[z,0,-x0*z],[0,z,-y0*z]])
o=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LANCZOS4,borderValue=bg); o=np.clip(cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),1.5),-.45,0),0,255)
Z=3; FT=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Poppins-ExtraBoldItalic' in l or 'Poppins-BoldItalic' in l][0]
m=Image.new('L',(W*Z,H*Z)); d=ImageDraw.Draw(m); f=ImageFont.truetype(FT,LAY['fz']*Z)
for t,x,y in LAY['words']: d.text((x*Z,y*Z),t,font=f,fill=255,anchor='lm')
P=np.array(LAY['arrow'],float); T_=np.array(LAY['tip'],float); u=np.linspace(0,1,400)[:,None]; C=(1-u)**3*P[0]+3*(1-u)**2*u*P[1]+3*(1-u)*u*u*P[2]+u**3*P[3]
for p,r in zip(C,np.linspace(6.5,8,400)): d.ellipse([(p[0]-r)*Z,(p[1]-r)*Z,(p[0]+r)*Z,(p[1]+r)*Z],fill=255)
q=T_-P[3]; q/=np.linalg.norm(q); n=np.array([-q[1],q[0]]); B=T_-q*60; d.polygon([tuple(v*Z) for v in (T_,B+n*30-q*5,B+q*13,B-n*30-q*5)],fill=255)
A=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(np.float32)[...,None]/255; cv2.imwrite(sys.argv[2],(o*(1-A)+np.array([24,20,16.])*A+.5).clip(0,255).astype(np.uint8))
