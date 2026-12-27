# SOLID version (v60): every muscle is a closed, inked shape; nothing fades into the skin.
# open forearm drawn stroke by stroke: plump muscles with hand-drawn fibres, tendons that feather into the red, bone between them, skin that fades in. Run inside thumb_a.py (s along 0 elbow..1.3 wrist, u across 0 bottom..1 top)
import cairocffi as cairo
from scipy.interpolate import PchipInterpolator as PI
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); A=lambda x:np.clip(x,0,1)[...,None]
Lx=np.linalg.norm(w-e); u=np.clip((r-lo)/np.maximum(hi-lo,1),-.2,1.2); Q=np.linspace(-.6,1.35,391); ip=np.clip((e+ax*Lx*Q[:,None]).round().astype(int),0,[ww-1,hh-1]); lo1,hi1=lo[ip[:,1],ip[:,0]],hi[ip[:,1],ip[:,0]]
Q0=.10
def XY(sv,uv):                                                                 # past the elbow every fibre simply carries on the way it was heading
    sv,uv=np.broadcast_arrays(np.asarray(sv,float),np.asarray(uv,float)); t0=(XY0(np.full(1,Q0+.07),np.full(1,.60))-XY0(np.full(1,Q0-.05),np.full(1,.60)))/.12; p=XY0(np.maximum(sv,Q0),uv); return p+t0*np.minimum(sv-Q0,0)[...,None]
def XY0(sv,uv): sv,uv=np.broadcast_arrays(np.asarray(sv,float),np.asarray(uv,float)); a,b=np.interp(sv,Q,lo1),np.interp(sv,Q,hi1); return e+ax*Lx*sv[...,None]+nx*(a+uv*(b-a))[...,None]
Z=3; bx0,by0,bx1,by1=460,400,1400,1130; BW,BH=(bx1-bx0)*Z,(by1-by0)*Z; sf_=cairo.ImageSurface(cairo.FORMAT_ARGB32,BW,BH); c_=cairo.Context(sf_); c_.scale(Z,Z); c_.translate(-bx0,-by0); c_.set_line_join(1); rr=np.random.RandomState(12)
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
# deep layer, then bone, then the muscles from back to front
q=np.linspace(.20,1.06,140); dw=np.clip((.93-q)/.30,0,1)**.7; poly(np.concatenate([XY(q,.50-.42*dw),XY(q,.54+.40*dw)[::-1]]),'#1f1a22'); [stroke(np.linspace(.90+.07*rr.rand(),1.30,20),np.full(20,v),9,'#a8252a' if os.environ.get('CHAIN') else '#cfa893',1,(0,1,1,1,1)) for v in []]
for i in range(0): a=.30+.35*rr.rand(); v=rr.rand(); stroke(np.linspace(a,a+.3,20),np.full(20,v),2.2,'#4a1a22' if i%2 else ('#6e0f17' if os.environ.get('CHAIN') else '#0f0c11'),.8)
CHN=bool(os.environ.get('CHAIN'))
if not CHN:
    muscle(Mus([(-.30,.64),(-.10,.63),(.12,.605),(.32,.60),(.65,.575),(1.12,.57)],[(-.15,0),(-.125,.035),(-.05,.085),(.05,.12),(.27,.17),(.60,.185),(.84,.12),(.98,.05),(1.04,0)]),0,.90,.9)
    muscle(Mus([(-.10,.22),(.0,.19),(.15,.135),(.35,.105),(.8,.10),(1.32,.14)],[(-.10,0),(-.075,.05),(.0,.095),(.12,.13),(.34,.175),(.62,.16),(.84,.11),(1.0,.055),(1.07,0)]),0,.88,.85)
    muscle(Mus([(-.24,.44),(-.08,.42),(.12,.385),(.34,.345),(.7,.315),(1.32,.34)],[(-.17,0),(-.14,.055),(-.05,.115),(.06,.15),(.32,.195),(.60,.165),(.84,.11),(1.0,.06),(1.12,0)]),0,.91,1.)
    muscle(Mus([(-.36,.80),(-.15,.82),(0,.835),(.22,.85),(.6,.885),(1.32,.84)],[(-.23,0),(-.20,.06),(-.11,.13),(.0,.17),(.20,.215),(.52,.175),(.80,.12),(1.0,.065),(1.11,0)]),0,.89,1.1)
else:                                                                           # chained: all muscle, thick almost to the wrist, no bone
    muscle(Mus([(-.30,.64),(-.10,.63),(.12,.605),(.32,.60),(.65,.585),(1.32,.52)],[(-.30,.06),(-.10,.085),(.05,.115),(.27,.15),(.60,.15),(.85,.11),(1.05,.06),(1.32,.045)]),-.10,.93,.9)
    muscle(Mus([(-.10,.22),(.0,.19),(.15,.135),(.35,.12),(.8,.11),(1.32,.12)],[(-.10,.06),(.0,.095),(.12,.13),(.34,.175),(.66,.165),(.90,.13),(1.32,.085)]),.05,1.0,.9)
    muscle(Mus([(-.24,.44),(-.08,.42),(.12,.385),(.34,.36),(.7,.35),(1.32,.33)],[(-.24,.08),(-.08,.12),(.06,.15),(.32,.20),(.64,.185),(.88,.13),(1.08,.075),(1.32,.06)]),-.05,.97,1.05)
    muscle(Mus([(-.36,.80),(-.15,.82),(0,.835),(.22,.84),(.6,.85),(1.32,.89)],[(-.36,.09),(-.15,.135),(-.02,.165),(.20,.215),(.55,.21),(.82,.15),(1.02,.09),(1.32,.08)]),-.14,.95,1.15)
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); paint_=np.zeros((hh,ww,3),np.float32); cov=np.zeros((hh,ww),np.float32); cov[by0:by1,bx0:bx1]=I_[...,3]/255; paint_[by0:by1,bx0:bx1]=I_[...,:3]
# the skin fades into it in brush strokes, with a warm flush around, so there is no cut edge
N=rng.randn(420,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=3.,sigmaY=1.3); N/=N.std(); nz=cv2.remap(N,(np.clip(s+.2,0,1.5)*26).astype(np.float32),(np.clip(u,0,1)*120).astype(np.float32),cv2.INTER_CUBIC)
up_=fg&(s<.25)&(s>-.6)&(r<hi+4)&(r>lo-60); MM=cv2.dilate(M.astype(np.uint8),np.ones((13,13)))>0; crs=np.interp(np.mgrid[0:hh,0:ww][0],[780,812,893,956,1000,1060],[1312,1300,1269,1225,1188,1120]); AR=g((MM&fg)|up_,.8)*np.clip((crs-8-np.mgrid[0:hh,0:ww][1])/8,0,1); W1=1.; wa=cov*AR*W1
sh_=np.clip(nbL/np.maximum(cv2.GaussianBlur(nbL,(0,0),60),1),.72,1.12) if 0 else 1.
flz=g(cov*AR*(s<.35),30); flush=np.clip(flz*2.0,0,1)*(1-wa)*g((al>.9)&(L>45),2)*0.; o=col*(1-flush[...,None])+(col*np.array([.60,.68,1.02],np.float32))*flush[...,None]             # warm glow on the skin round it
Ls=g(np.where(M|up_,L,0),16)/np.maximum(g(M|up_,16),1e-3); k_=np.clip((.12-s)/.30,0,1)*.55; tone_=np.ones_like(s)                                                  # near the skin it takes on the arm's own light and shade
o=o*(1-wa[...,None])+paint_*(AR*W1)[...,None]
edge=np.clip(.97+.03*np.minimum(cv2.distanceTransform((al>.5).astype(np.uint8),2,5),26)/26,0,1); o=o*(1-wa[...,None])+o*(edge*wa)[...,None]                                       # the arm turns away at its edges
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.6-g(db,1.3),0,1)*(al>.02)*np.clip(g((M|up_)&(s>-.34)&(s<1.2),3)*1.6,0,1)); col=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]
