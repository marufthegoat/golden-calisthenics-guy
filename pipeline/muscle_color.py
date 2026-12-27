# COLOUR-CODED version (v63): v55's soft fade, one colour per muscle like the anatomy chart.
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
PAL=dict(red=('#eb5639', '#af2e1f', '#661710', '#fa9a77', '#ffe2c7', '#f6dec9', '#d3a189', '#fff2e2'),blue=('#3380c6','#1c5396','#113158','#68b0dd','#b4d8ea','#eee3d2','#b3aca4','#d9ecf2'),yellow=('#f2d332', '#c6931e', '#71510f', '#fbec82', '#fff0cf', '#f8e6c2', '#d2b176', '#fff4e4'),green=('#49c64e', '#27872f', '#164918', '#a1ea90', '#f2f0cd', '#e7e7c8', '#abb483', '#fdf4e4'),purple=('#a13ecf', '#642191', '#37104f', '#d490e0', '#fae1de', '#efd9d8', '#bd92aa', '#fef2e6'),orange=('#f58a1c', '#ba530f', '#672a07', '#ffbe64', '#ffe7c7', '#f7e0c4', '#d1a074', '#fff2e2'))
def pal(n): global RED,DK,DK2,LT,LT2,IV,IV2,IV3; RED,DK,DK2,LT,LT2,IV,IV2,IV3=PAL[n]
def muscle(m,red0,red1,big=1.):
    poly(m.region(red0+.25,m.b),IV); poly(m.region(red0+.30,m.b,-1,-.35),IV2)             # tendon underneath, shaded on its lower side
    for v in np.linspace(-.55,.6,3): m.fib(red1-.05+rr.rand()*.05,m.b,v,1.5,IV2,.8,(0,1,1,.7,.4))
    for i in range(int(60*big)):
        v=-.95+1.9*rr.rand(); m.fib(max(red0-.17*rr.rand(),m.a),red0+.30,v,9*big,RED if v>-.3 else DK,.34,(0,.35,.7,1,1))
    for i in range(int(70*big)):
        v=-.95+1.9*rr.rand(); m.fib(max(red0-.10+.32*rr.rand()**.8,m.a),red0+.42,v,6.5*big,RED if v>-.45 else DK,.55,(0,.3,.6,.9,1))
    poly(m.region(red0+(.20 if os.environ.get('CHAIN') else .33),red1),RED)
    n=int(46*big)
    for i in range(n):                                                          # the red runs out over the tendon in uneven points, at both ends
        v=-.97+1.94*(i+.5)/n; k=DK if v<-.45 else RED; m.fib(red1-.12,red1+.03+.10*rr.rand()*(1-.5*v*v),v,8.5*big,k,1,(1,1,.9,.45,0)); m.fib(red0+.04+.20*rr.rand(),red0+.42,v,7.0*big,k,.9,(0,.3,.6,.9,1))
    poly(m.shade(red0+.02,red1+.03,-.48),DK,.95); poly(m.shade(red0+.12,red1-.02,-.76),DK2,.75)
    for i in range(int(30*big)):                                                # shadow side breaks up into fibres
        v=-.62+.42*rr.rand(); a=red0+.08+rr.rand()*(red1-red0)*.45; m.fib(a,min(a+.18+.25*rr.rand(),red1+.03),v,4.2,DK,.95)
    for i in range(int(42*big)):                                                # fine dark fibres everywhere
        v=-.9+1.8*rr.rand(); a=red0-.06+rr.rand()*(red1-red0)*.68; m.fib(a,min(a+.16+.28*rr.rand(),red1+.05),v,2.0,DK2 if v<-.2 else DK,.85)
    md=red0+(red1-red0)*.46; L_=(red1-red0)
    for i in range(int(20*big)):                                                # light gathers on the bulge
        v=.50+.27*rr.randn()*.9; v=np.clip(v,.02,.88); z_=L_*(.34-.22*abs(v-.45))*(.6+.6*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,5.6*big,LT,.95)
    for i in range(int(8*big)):
        v=np.clip(.50+.15*rr.randn(),.2,.8); z_=L_*.17*(.5+.8*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,3.6*big,LT2,.95)
    for i in range(int(7*big)): v=-.6+1.3*rr.rand(); m.fib(red1-.10-.06*rr.rand(),red1+.12,v,2.6,IV3,.9)     # and white creeps back into the red
    q=np.linspace(m.a,m.b,120); pr=np.interp(q,[m.a,red0+.04,red0+.24,md,red1,m.b],[0,.0,.66,1,.7,.45])
    for v in(-1,1): stroke(q,m.U(q,v),(6.4 if v<0 else 4.6)*big**.4,INK,1,tuple(pr))
# deep layer, then bone, then the muscles from back to front
q=np.linspace(.30,1.30,140); poly(np.concatenate([XY(q,-.03),XY(q,1.03)[::-1]]),'#1f1a22'); q=np.linspace(.93,1.30,40); [stroke(np.linspace(.90+.07*rr.rand(),1.30,20),np.full(20,v),9,'#a8252a' if os.environ.get('CHAIN') else '#cfa893',1,(0,1,1,1,1)) for v in np.linspace(0,1,34)]
for i in range(70): a=.30+.35*rr.rand(); v=rr.rand(); stroke(np.linspace(a,a+.3,20),np.full(20,v),2.2,'#4a1a22' if i%2 else ('#6e0f17' if os.environ.get('CHAIN') else '#0f0c11'),.8)
CHN=bool(os.environ.get('CHAIN'))
if not CHN:
    pal('orange'); muscle(Mus([(-.24,.03),(-.10,-.02),(.04,-.045),(.20,.03)],[(-.24,.03),(-.12,.075),(.0,.085),(.12,.055),(.20,.0)]),-.16,.06,.6)
    pal('purple'); muscle(Mus([(-0.18,0.077),(-0.10,0.058),(0.00,0.015),(0.30,-0.020),(0.60,-0.018),(0.90,0.010),(1.32,0.055)],[(-0.18,0.020),(-0.10,0.037),(0.00,0.035),(0.30,0.050),(0.60,0.062),(0.90,0.090),(1.32,0.115)]),.0,.74,.5)
    pal('green'); muscle(Mus([(-0.14,0.133),(-0.10,0.107),(0.00,0.065),(0.30,0.048),(0.60,0.065),(0.90,0.118),(1.32,0.188)],[(-0.14,0.010),(-0.10,0.012),(0.00,0.015),(0.30,0.018),(0.60,0.020),(0.90,0.023),(1.32,0.022)]),.0,.82,.3)
    pal('yellow'); muscle(Mus([(-0.24,0.199),(-0.10,0.175),(0.00,0.135),(0.30,0.128),(0.60,0.168),(0.90,0.250),(1.32,0.315)],[(-0.24,0.040),(-0.10,0.055),(0.00,0.055),(0.30,0.062),(0.60,0.082),(0.90,0.110),(1.32,0.105)]),-.04,.80,.75)
    pal('blue'); muscle(Mus([(-0.30,0.423),(-0.10,0.405),(0.00,0.375),(0.30,0.350),(0.60,0.400),(0.90,0.530),(1.32,0.570)],[(-0.30,0.110),(-0.10,0.175),(0.00,0.185),(0.30,0.160),(0.60,0.150),(0.90,0.170),(1.32,0.150)]),-.10,.62,1.2)
    pal('red'); muscle(Mus([(-0.30,0.787),(-0.10,0.790),(0.00,0.795),(0.30,0.785),(0.60,0.800),(0.90,0.850),(1.32,0.855)],[(-0.30,0.140),(-0.10,0.210),(0.00,0.235),(0.30,0.275),(0.60,0.250),(0.90,0.150),(1.32,0.135)]),-.14,.58,1.4)
else:                                                                           # chained: all muscle, thick almost to the wrist, no bone
    muscle(Mus([(-.30,.64),(-.10,.63),(.12,.605),(.32,.60),(.65,.585),(1.32,.52)],[(-.30,.06),(-.10,.085),(.05,.115),(.27,.15),(.60,.15),(.85,.11),(1.05,.06),(1.32,.045)]),-.10,.93,.9)
    muscle(Mus([(-.10,.22),(.0,.19),(.15,.135),(.35,.12),(.8,.11),(1.32,.12)],[(-.10,.06),(.0,.095),(.12,.13),(.34,.175),(.66,.165),(.90,.13),(1.32,.085)]),.05,1.0,.9)
    muscle(Mus([(-.24,.44),(-.08,.42),(.12,.385),(.34,.36),(.7,.35),(1.32,.33)],[(-.24,.08),(-.08,.12),(.06,.15),(.32,.20),(.64,.185),(.88,.13),(1.08,.075),(1.32,.06)]),-.05,.97,1.05)
    muscle(Mus([(-.36,.80),(-.15,.82),(0,.835),(.22,.84),(.6,.85),(1.32,.89)],[(-.36,.09),(-.15,.135),(-.02,.165),(.20,.215),(.55,.21),(.82,.15),(1.02,.09),(1.32,.08)]),-.14,.95,1.15)
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); paint_=np.zeros((hh,ww,3),np.float32); cov=np.zeros((hh,ww),np.float32); cov[by0:by1,bx0:bx1]=I_[...,3]/255; paint_[by0:by1,bx0:bx1]=I_[...,:3]
# the skin fades into it in brush strokes, with a warm flush around, so there is no cut edge
N=rng.randn(420,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=3.,sigmaY=1.3); N/=N.std(); nz=cv2.remap(N,(np.clip(s+.2,0,1.5)*26).astype(np.float32),(np.clip(u,0,1)*120).astype(np.float32),cv2.INTER_CUBIC)
up_=fg&(s<.25)&(s>-.6)&(r<hi+4)&(r>lo-60); MM=cv2.dilate(M.astype(np.uint8),np.ones((13,13)))>0; crs=np.interp(np.mgrid[0:hh,0:ww][0],[780,812,893,956,1000,1060],[1312,1300,1269,1225,1188,1120]); AR=g((MM&fg)|up_,1.2)*np.clip((crs-8-np.mgrid[0:hh,0:ww][1])/38,0,1); W1=np.clip((1.12-s+.028*nz)/.030+.2,0,1); wa=cov*AR*W1
sh_=np.clip(nbL/np.maximum(cv2.GaussianBlur(nbL,(0,0),60),1),.72,1.12) if 0 else 1.
flz=g(cov*AR*(s<.35),30); flush=np.clip(flz*2.0,0,1)*(1-wa)*g((al>.9)&(L>45),2)*0.*AR; o=col*(1-flush[...,None])+(col*np.array([.60,.68,1.02],np.float32))*flush[...,None]             # warm glow on the skin round it
Ls=g(np.where(M|up_,L,0),16)/np.maximum(g(M|up_,16),1e-3); k_=np.clip((.12-s)/.30,0,1)*.55; tone_=np.clip(Ls/165,.90,1.08)*k_+(1-k_)                                                  # near the skin it takes on the arm's own light and shade
lk_=((L>78)&(al>.9)&fg).astype(np.float32); sl_=np.stack([g(col[...,c_i]*lk_,9)/np.maximum(g(lk_,9),1e-3) for c_i in range(3)],-1); lt_=np.clip(sl_/hx('#f0c49c'),.42,1.04); LGT=float(os.environ.get('LGT','.85')); lt_=1-LGT*(1-lt_); lt_[g(lk_,9)<.02]=.6                 # the very light and warm shade of his arm, laid over the muscles
o=o*(1-wa[...,None])+paint_*lt_*(AR*W1)[...,None]
edge=np.clip(.94+.06*np.minimum(cv2.distanceTransform((al>.5).astype(np.uint8),2,5),26)/26,0,1); o=o*(1-wa[...,None])+o*(edge*wa)[...,None]                                       # the arm turns away at its edges
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.6-g(db,1.3),0,1)*(al>.02)*g(M&(s>-.1)&(s<1.2),3)); col=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]
