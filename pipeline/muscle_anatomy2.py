# CONNECTED version (v62): the real forearm muscles, placed from the model's own muscle map for this camera (rig/tc_id.png). Every muscle tapers in at its real origin above the elbow and runs as a tendon over the wrist to where it attaches on the hand. No cut lines, no fading.
# open forearm drawn stroke by stroke: plump muscles with hand-drawn fibres, tendons that feather into the red, bone between them, skin that fades in. Run inside thumb_a.py (s along 0 elbow..1.3 wrist, u across 0 bottom..1 top)
import cairocffi as cairo
from scipy.interpolate import PchipInterpolator as PI
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); A=lambda x:np.clip(x,0,1)[...,None]
Lx=np.linalg.norm(w-e); u=np.clip((r-lo)/np.maximum(hi-lo,1),-.2,1.2); Q=np.linspace(-.6,1.35,391); ip=np.clip((e+ax*Lx*Q[:,None]).round().astype(int),0,[ww-1,hh-1]); lo1,hi1=lo[ip[:,1],ip[:,0]],hi[ip[:,1],ip[:,0]]
Q0=.10
def XY(sv,uv):                                                                 # past the elbow every fibre simply carries on the way it was heading
    sv,uv=np.broadcast_arrays(np.asarray(sv,float),np.asarray(uv,float)); t0=(XY0(np.full(1,Q0+.07),np.full(1,.60))-XY0(np.full(1,Q0-.05),np.full(1,.60)))/.12; p=XY0(np.maximum(sv,Q0),uv); return p+t0*np.minimum(sv-Q0,0)[...,None]
def XY0(sv,uv): sv,uv=np.broadcast_arrays(np.asarray(sv,float),np.asarray(uv,float)); a,b=np.interp(sv,Q,lo1),np.interp(sv,Q,hi1); return e+ax*Lx*sv[...,None]+nx*(a+uv*(b-a))[...,None]
Z=3; bx0,by0,bx1,by1=140,240,1400,1130; BW,BH=(bx1-bx0)*Z,(by1-by0)*Z; sf_=cairo.ImageSurface(cairo.FORMAT_ARGB32,BW,BH); c_=cairo.Context(sf_); c_.scale(Z,Z); c_.translate(-bx0,-by0); c_.set_line_join(1); rr=np.random.RandomState(12)
rgb_=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def poly(P,k,al_=1.): c_.move_to(*P[0]); [c_.line_to(*q) for q in P[1:]]; c_.close_path(); c_.set_source_rgba(*rgb_(k),al_); c_.fill()
def stroke(S_,U_,wd,k,al_=1.,prof=(0,.5,1,.5,0)):                               # one brush stroke, thin at both ends
    P=XY(S_,U_); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N_=np.stack([-T[:,1],T[:,0]],1)*(np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(prof)),prof)*wd/2)[:,None]; poly(np.concatenate([P-N_,(P+N_)[::-1]]),k,al_)
class Mus:
    def __init__(m,c,hw): m.c,m.h=PI(*zip(*c)),PI(*zip(*hw)); m.a,m.b=hw[0][0],hw[-1][0]
    def U(m,s_,v): return m.c(s_)+m.h(s_)*v
    def region(m,s0,s1,v0=-1,v1=1): q=np.linspace(s0,s1,90); return np.concatenate([XY(q,m.U(q,v0)),XY(q,m.U(q,v1))[::-1]])
    def shade(m,s0,s1,v1,ln=.30): q=np.linspace(s0,s1,120); return np.concatenate([XY(q,m.U(q,-1)),XY(q,m.U(q,np.interp(q,[s0,s0+ln,s1-.10,s1],[-1,v1,v1,-1])))[::-1]])
    def fib(m,s0,s1,v,wd,k,al_=1.,prof=(0,.6,1,.6,0),bow=0.): q=np.linspace(s0,s1,40); stroke(q,m.U(q,v+bow*np.sin(np.linspace(0,np.pi,40))),wd,k,al_,prof)
INK,RED,DK,DK2,LT,LT2,IV,IV2,IV3='#12060a','#ea2f2c','#ab121c','#64060f','#ff7563','#ffe0d4','#fff6ea','#e2c4b4','#ffffff'
def path(P): c_.move_to(*P[0]); [c_.line_to(*q) for q in P[1:]]; c_.close_path()
def muscle(m,red0,red1,big=1.):
    a0=m.a; c_.save(); path(m.region(a0,m.b)); c_.clip(); poly(m.region(a0,m.b),IV); poly(m.region(red1-.12,m.b,-1,-.35),IV2)
    for v in np.linspace(-.5,.5,3): m.fib(red1-.05,m.b,v,1.5,'#c9a494',.8,(0,1,1,.7,.4))
    poly(m.region(a0,red1),RED); n=int(46*big); L_=red1-a0; md=a0+L_*.42
    for i in range(n): v=-.97+1.94*(i+.5)/n; m.fib(red1-.12,red1+.03+.10*rr.rand()*(1-.5*v*v),v,8.5*big,DK if v<-.45 else RED,1,(1,1,.9,.45,0))
    poly(m.region(a0,red1+.03,-1.02,-.48),DK); poly(m.shade(a0+.10,red1-.02,-.76),DK2,.8)
    for i in range(int(30*big)): v=-.62+.42*rr.rand(); a=a0+.02+rr.rand()*L_*.6; m.fib(a,min(a+.18+.25*rr.rand(),red1+.03),v,4.2,DK,.95)
    for i in range(int(34*big)): v=-.9+1.8*rr.rand(); a=a0+rr.rand()*L_*.7; m.fib(a,min(a+.16+.28*rr.rand(),red1+.05),v,2.0,DK2 if v<-.2 else DK,.8)
    for i in range(int(22*big)): v=np.clip(.48+.24*rr.randn(),.02,.88); z_=L_*(.36-.24*abs(v-.45))*(.6+.6*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,5.6*big,LT,.95)
    for i in range(int(7*big)): v=np.clip(.50+.15*rr.randn(),.2,.8); z_=L_*.17*(.5+.8*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,3.6*big,LT2,.95)
    c_.restore(); q=np.linspace(a0,m.b,200); pr=np.interp(q,[a0,a0+.05,red1-.1,red1+.05,m.b],[1,1,1,.62,.45]); [stroke(q,m.U(q,v),6.4*big**.4,INK,1,tuple(pr)) for v in(-1,1)]; p0=XY(np.array([a0]),m.U(np.array([a0]),0))[0]; c_.arc(p0[0],p0[1],3.0,0,7); c_.fill()
class Mus:                                                                      # same brushes as before, but bent between two borders (v -1 lower border, 1 upper)
    def __init__(m,lo_,hi_,a=0.,b=8.): m.l,m.h,m.a,m.b=lo_,hi_,a,b
    def P(m,t,v): t=np.asarray(t,float); v=(np.broadcast_to(np.asarray(v,float),t.shape)+1)/2; return m.l(t)*(1-v)[:,None]+m.h(t)*v[:,None]
    def region(m,t0,t1,v0=-1,v1=1): q=np.linspace(t0,t1,120); return np.concatenate([m.P(q,v0),m.P(q,v1)[::-1]])
    def fib(m,t0,t1,v,wd,k,al_=1.,prof=(0,.6,1,.6,0)):
        q=np.linspace(max(t0,m.a),min(t1,m.b),50); line(m.P(q,v),wd,k,al_,prof)
def line(P,wd,k,al_=1.,prof=(1,1)): T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N_=np.stack([-T[:,1],T[:,0]],1)*(np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(prof)),prof)*wd/2)[:,None]; poly(np.concatenate([P-N_,(P+N_)[::-1]]),k,al_)
def muscle(m,red1,big=1.,md=2.6,lit=1.,dk0=-.45):                               # red belly from the elbow to station red1, pale tendon after it
    c_.save(); path(m.region(m.a,m.b)); c_.clip(); poly(m.region(m.a,m.b),IV); poly(m.region(red1-.6,m.b,-1,-.30),IV2); L_=red1-m.a
    for v in np.linspace(-.5,.5,2): m.fib(red1-.2,m.b,v,1.6,'#c9a494',.8,(0,1,1,1,1))
    poly(m.region(m.a,red1-.35),RED); n=int(26*big)
    for i in range(n): v=-.97+1.94*(i+.5)/n; m.fib(red1-1.0,red1-.05+.55*rr.rand()*(1-.6*v*v),v,13*big,DK if v<dk0 else RED,1,(1,1,.9,.5,0))
    poly(m.region(m.a,red1-.3,-1.05,dk0),DK); poly(m.region(m.a,red1-.5,-1.05,-1+(dk0+1)*.42),DK2,.85)
    for i in range(int(24*big)): v=dk0-.12+.34*rr.rand(); a=m.a+rr.rand()*L_*.7; m.fib(a,min(a+.9+1.2*rr.rand(),red1),v,4.6,DK,.95)
    for i in range(int(26*big)): v=-.9+1.8*rr.rand(); a=m.a+rr.rand()*L_*.75; m.fib(a,min(a+.8+1.4*rr.rand(),red1+.2),v,2.0,DK2 if v<-.2 else DK,.75)
    for i in range(int(20*big*lit)): v=np.clip(.45+.24*rr.randn(),.0,.86); z_=L_*(.34-.22*abs(v-.45))*(.55+.6*rr.rand()); o_=(rr.rand()-.5)*.5; m.fib(md+o_-z_,md+o_+z_,v,6.4*big,LT,.95)
    for i in range(int(6*big*lit)): v=np.clip(.48+.13*rr.randn(),.2,.75); z_=L_*.15*(.5+.8*rr.rand()); o_=(rr.rand()-.5)*.4; m.fib(md+o_-z_,md+o_+z_,v,4.*big,LT2,.95)
    c_.restore(); q=np.linspace(m.a,m.b,200); pr=np.interp(q,[m.a,m.a+.5,red1-.6,red1+.6,m.b],[.7,1,1,.7,.22]); [line(f(q),6.6,INK,1,tuple(pr)) for f in(m.l,m.h)]
# all points are picture coordinates (1920x1080); O_ moves them into the shot
from scipy.interpolate import PchipInterpolator as PC
O_=np.array([-105,90.]); SEC=[((990,872),(1146,676)),((921,785),(1036,641)),((844,706),(938,588)),((762,635),(842,535))]
at_=lambda v:[np.array(a,float)+(np.array(b,float)-np.array(a,float))*q for (a,b),q in zip(SEC,v)]
def cur(P_): P_=np.array(P_,float)+O_; k_=np.arange(len(P_)); q=np.linspace(0,len(P_)-1,40*(len(P_)-1)+1); D=np.stack([PC(k_,P_[:,j])(q) for j in(0,1)],-1); D=np.concatenate([2*D[0]-D[1:61][::-1],D,2*D[-1]-D[-61:-1][::-1]]); w_=np.exp(-.5*(np.arange(-60,61)/17.)**2); w_/=w_.sum(); D=np.stack([np.convolve(D[:,j],w_,'valid') for j in(0,1)],-1); return lambda t:np.stack([np.interp(t,q,D[:,0]),np.interp(t,q,D[:,1])],-1)
def tendon(C_,W_):                                                              # centre line + half widths -> lower and upper edge
    C_=np.array(C_,float); T=np.gradient(C_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.stack([-T[:,1],T[:,0]],1); N_*=np.sign((N_@np.array([.6,-.8])))[:,None]; W_=np.array(W_,float)[:,None]; return list(C_-N_*W_),list(C_+N_*W_)
def make(e_lo,v_lo,e_hi,v_hi,C_,W_,a=0.): l_,h_=tendon(C_,W_); L_=list(map(np.array,e_lo))+at_(v_lo)+l_; H_=list(map(np.array,e_hi))+at_(v_hi)+h_; return Mus(cur(L_),cur(H_),a,len(L_)-1.)
E1=[(1414,716),(1386,738),(1345,737),(1290,718),(1227,694)]; E2=[(1414,716),(1381,783),(1338,832),(1270,846),(1185,825)]; E3=[(1413,718),(1380,786),(1343,850),(1280,893),(1150,880)]
E4=[(1413,718),(1380,786),(1343,850),(1272,899),(1128,902)]; E5=[(1413,718),(1380,786),(1343,850),(1262,905),(1106,917)]; E6=[(1413,718),(1380,786),(1343,850),(1245,926),(1075,950)]
v1,v2,v3,v4,v5=(1.03,1.02,.80),(.45,.38,.36),(.27,.26,.27),(.15,.15,.14),(.04,-.05,-.09)
flex=make(E1,v1+(.76,),E1,(1.03,1.06,1.14,1.12),[(727,484),(668,436),(620,408),(594,388)],[15,11,7,2])
br=make(E2,v2+(.50,),E1,v1+(.70,),[(722,509),(664,462),(616,428),(584,410)],[10,9,7,2])
ecrl=make(E3,v3+(.33,),E2,v2+(.47,),[(708,527),(644,477),(580,429),(530,399),(500,384)],[9,9,8,5,.3],1.)
ecrb=make(E4,v4+(.19,),E3,v3+(.30,),[(698,541),(636,492),(580,452)],[8,7,2],2.75)
ed=make(E5,v5+(-.02,),E4,v4+(.16,),[(690,551),(630,500),(570,452),(512,420),(474,401)],[12,11,10,7,.3],2.85)
anc=Mus(cur(E6+at_((-.10,))),cur(E5+at_((.045,))),2.9,5.)
def fade0(m,t0,t1):                                                               # short pale tendon where a muscle starts at the elbow
    c_.save(); path(m.region(m.a,t1+.4)); c_.clip(); poly(m.region(m.a,t0),IV); [m.fib(t0-.15,t0+(t1-t0)*(.4+.6*rr.rand()),v,6,IV,1,(1,1,.7,0)) for v in np.linspace(-.9,.9,9)]; c_.restore()
def slip(C_,W_,n=1): l_,h_=tendon(C_,W_); return Mus(cur(l_),cur(h_),0.,len(C_)-1.)
def pale(m): c_.save(); path(m.region(m.a,m.b)); c_.clip(); poly(m.region(m.a,m.b),IV); poly(m.region(m.a,m.b,-1,-.25),IV2); c_.restore(); q=np.linspace(m.a,m.b,120); [line(f(q),4.4,INK,1,(.6,1,1,.7)) for f in(m.l,m.h)]
def ridge(C_,W_):                                                              # the same tendon carrying on under the skin of the hand: light on top, shade below, one thin line
    m=slip(C_,W_); q=np.linspace(0,m.b,140); poly(m.region(0,m.b,-.1,1),'#f9d9b8',.62); poly(np.concatenate([m.P(q,-1.5),m.P(q,-.55)[::-1]]),'#7d4532',.55); line(m.P(q,-1.),3.6,INK,.95,(0,.7,1,.9,.5,0)); line(m.P(q,1.05),2.0,'#8d5039',.7,(0,1,1,.6,0))
ridge([(512,418),(450,388),(388,352),(334,316),(300,286)],[5,7.5,8,7,2]); ridge([(520,412),(462,378),(408,340),(366,304)],[3,6.5,6.5,2]); ridge([(528,360),(500,328),(470,288),(456,260),(450,246)],[5,7.5,8,5,1])
bed=np.concatenate([cur([(1262,908),(1160,948),(1075,950)]+at_((-.12,-.12,-.12,-.10)))(np.linspace(0,6,150)),cur([(1227,694)]+at_((1.06,1.08,1.1,1.0)))(np.linspace(0,4,100))[::-1]]); poly(bed,'#4a0810')
muscle(flex,8.6,.7,6.8,.7)
muscle(anc,5.6,.6,3.9,.6); fade0(anc,3.0,3.3)
muscle(ecrb,8.7,.7,5.2,.8); muscle(ecrl,7.9,.95,4.4,1.); muscle(br,8.0,1.35,4.5,1.2,-.5)
def thumb(C_,W_,r0):                                                            # long thumb muscle: red where it wraps over, then tendon up the thumb
    m=slip(C_,W_); c_.save(); path(m.region(0,m.b)); c_.clip(); poly(m.region(0,m.b),IV); poly(m.region(r0,m.b,-1,-.25),IV2); poly(m.region(0,r0),RED); [m.fib(r0-.3,r0+.05+.45*rr.rand(),v,4.6,RED if v>-.4 else DK,1,(1,1,.8,0)) for v in np.linspace(-.9,.9,9)]; poly(m.region(0,r0,-1,-.35),DK); [m.fib(.3,r0-.1,v,w_,k,.9,(0,1,1,0)) for v,w_,k in((.35,3.6,LT),(.6,2.6,LT),(-.1,2.,DK2))]; c_.restore(); q=np.linspace(0,m.b,160); [line(f(q),5.4,INK,1,(1,1,1,.8,.3)) for f in(m.l,m.h)]
thumb([(888,728),(812,632),(748,560),(688,490),(634,434),(588,396),(560,370)],[10,16,16,11,9,7,.3],2.7)
thumb([(872,728),(790,634),(726,564),(668,496),(612,440),(558,391),(518,350),(497,324)],[8,15,15,11,9.5,8.5,6,.3],2.6)
muscle(ed,8.9,.75,5.6,.7); fade0(ed,3.0,3.35); fade0(ecrb,2.95,3.3)
XX_,YY_=np.meshgrid(np.arange(ww),np.arange(hh)); wm=np.full((hh,ww),255,np.uint8)
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); paint_=np.zeros((hh,ww,3),np.float32); cov=np.zeros((hh,ww),np.float32); cov[by0:by1,bx0:bx1]=I_[...,3]/255; paint_[by0:by1,bx0:bx1]=I_[...,:3]
# the skin fades into it in brush strokes, with a warm flush around, so there is no cut edge
N=rng.randn(420,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=3.,sigmaY=1.3); N/=N.std(); nz=cv2.remap(N,(np.clip(s+.2,0,1.5)*26).astype(np.float32),(np.clip(u,0,1)*120).astype(np.float32),cv2.INTER_CUBIC)
up_=fg&(s<.25)&(s>-.6)&(r<hi+4)&(r>lo-60); MM=cv2.dilate(M.astype(np.uint8),np.ones((13,13)))>0; crs=np.interp(np.mgrid[0:hh,0:ww][0],[780,812,893,956,1000,1060],[1312,1300,1269,1225,1188,1120]); AR=g((al>.5)&fg,.8); W1=1.; wa=cov*AR*W1
sh_=np.clip(nbL/np.maximum(cv2.GaussianBlur(nbL,(0,0),60),1),.72,1.12) if 0 else 1.
flz=g(cov*AR*(s<.35),30); flush=np.clip(flz*2.0,0,1)*(1-wa)*g((al>.9)&(L>45),2)*0.; o=col*(1-flush[...,None])+(col*np.array([.60,.68,1.02],np.float32))*flush[...,None]             # warm glow on the skin round it
Ls=g(np.where(M|up_,L,0),16)/np.maximum(g(M|up_,16),1e-3); k_=np.clip((.12-s)/.30,0,1)*.55; tone_=np.ones_like(s)                                                  # near the skin it takes on the arm's own light and shade
o=o*(1-wa[...,None])+paint_*(AR*W1)[...,None]
edge=np.clip(.97+.03*np.minimum(cv2.distanceTransform((al>.5).astype(np.uint8),2,5),26)/26,0,1); o=o*(1-wa[...,None])+o*(edge*wa)[...,None]                                       # the arm turns away at its edges
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.6-g(db,1.3),0,1)*(al>.02)*np.clip(g((XX_>500)&(XX_<1112)&(YY_>470),2),0,1)); col=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]
