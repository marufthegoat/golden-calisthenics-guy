# the open forearm for the close-up: dark arm, bones, skinny red muscles. Run inside thumb_b.py
hh,ww=H,W; rng=np.random.RandomState(3)
e,w=np.array(J['Llo']),np.array(J['Lhand']); Lx=np.linalg.norm(w-e); ax=(w-e)/Lx; nx=np.array([-ax[1],ax[0]]); nx=nx if nx[1]<0 else -nx; yy,xx=np.mgrid[:H,:W].astype(np.float32); s=((xx-e[0])*ax[0]+(yy-e[1])*ax[1])/Lx; r=(xx-e[0])*nx[0]+(yy-e[1])*nx[1]
bins=np.arange(.26,1.2,.01); A1,B1=[],[]
for b in bins:                                                                  # the arm's two edges, read off the outline
    P=e+ax*Lx*b; v=[]
    for sg_ in(-1,1):
        t=0
        while t<400:
            x_,y_=(P+nx*sg_*t).round().astype(int)
            if y_>=H-4 or not(0<=x_<W) or bgm[min(max(y_,0),H-1),x_]: break
            t+=1
        v.append(sg_*t if y_<H-4 else np.nan)
    A1.append(v[0]); B1.append(v[1])
A1,B1=np.array(A1,float),np.array(B1,float); sm=lambda v:np.convolve(np.pad(v,4,mode='edge'),np.ones(9)/9,'valid')
def ext(v,k):                                                                   # carry the edges on past where they can be seen
    ok=~np.isnan(v); f=np.polyfit(bins[ok][:18],v[ok][:18],1); q_=np.arange(-.4,1.2,.01); o=np.interp(q_,bins[ok],v[ok]); m_=q_<bins[ok][0]; o[m_]=np.interp(bins[ok][0],bins[ok],v[ok])+f[0]*k*(q_[m_]-bins[ok][0]); return q_,sm(o)
qs,lo_=ext(A1,.5); _,hi_=ext(B1,.6); lo,hi=np.interp(s,qs,lo_),np.interp(s,qs,hi_); u=(r-lo)/np.maximum(hi-lo,1)
src_=open('muscle_paint.py').read(); a_=src_.index("Q=np.linspace(-.6"); b_=src_.index("# deep layer"); code=src_[a_:b_]; code=code[:code.index(';')+1]+' lo1,hi1=np.interp(Q,qs,lo_),np.interp(Q,qs,hi_)'+code[code.index('\n'):]
import re; code=code.replace('Q0=.10','Q0=-.5'); code=re.sub(r'Z=3; bx0,by0,bx1,by1=[\d,]+',"Z=2; bx0,by0,bx1,by1=520,420,1900,1260",code); exec(code)
KW_=1.55; st0=stroke; stroke=lambda S_,U_,wd,k,al_=1.,prof=(0,.5,1,.5,0):st0(S_,U_,wd*KW_,k,al_,prof)
# the arm goes dark so the red and the bone stand out
GR,GR2,GR3='#3d424c','#2a2e36','#596170'; W0=.99
q=np.linspace(.34,W0,120); poly(np.concatenate([XY(q,-.03),XY(q,1.03)[::-1]]),GR)
for i in range(90): v=-.02+1.04*(i+.5)/90; stroke(np.linspace(.10+.16*rr.rand(),.46,24),np.full(24,v),5,GR,.9,(0,.4,.9,1,1)); 0
for i in range(34): v=.02+.20*rr.rand(); a=.25+.5*rr.rand(); stroke(np.linspace(a,a+.3,20),np.full(20,v),4,GR2,.8)
for i in range(26): v=.80+.17*rr.rand(); a=.3+.45*rr.rand(); stroke(np.linspace(a,a+.25,20),np.full(20,v),3,GR3,.75)
def bone(c,h):
    B_=Mus(c,h); a,b=B_.a,B_.b; poly(B_.region(a,b),'#e6dfd2'); poly(B_.region(a,b,-1,-.30),'#b3aa9d'); poly(B_.region(a,b,.22,.62),'#fbf7ee')
    for v,z in((-.05,.55),(-.6,.62),(.1,.8)): B_.fib(z,z+.2,v,1.5,'#8f867b',.8)
    q=np.linspace(a,b,90); [stroke(q,B_.U(q,v),4.4,INK,1,(1,1,1)) for v in(-1,1)]
def shp2(p): c_.move_to(*p[0]); [c_.line_to(*k) for k in p[1:]]; c_.set_source_rgb(*rgb_(INK)); c_.set_line_width(5); c_.stroke()
exec(open('muscle_b_parts.py').read())
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); pa=np.zeros((H,W,3),np.float32); cov=np.zeros((H,W),np.float32); cov[by0:by1,bx0:bx1]=I_[...,3]/255; pa[by0:by1,bx0:bx1]=I_[...,:3]
AR=g(fg&(u<1.06)&(u>-.1)&(s<1.15),1.2); wa=cov*AR; gl=np.clip(g(cov*(s<.45),40)*1.8,0,1)*(1-wa)*g((s<.42)&(u<1.0)&fg,14)*.40; col=col*(1-gl[...,None])+col*np.array([.62,.70,1.02],np.float32)*gl[...,None]
line0=np.clip((95-lum)/55,0,1)*(cv2.distanceTransform(fg.astype(np.uint8),2,5)<8); t_=np.clip((1.13+.03*np.sin(u*3.1)-s)/.17,0,1); gm=t_*t_*(3-2*t_)*(s>.6)*g(fg&(s<1.3)&(u>-.15)&(u<1.15),1.2); col=col*(1-gm[...,None])+hx(GR)*gm[...,None]; fade_=np.clip((s-.02)/.10,0,1); wa=wa*fade_; pa=pa*fade_[...,None]; col=col*(1-wa[...,None])+pa*AR[...,None]; col=col*(1-line0[...,None])+hx(INK)*line0[...,None]
