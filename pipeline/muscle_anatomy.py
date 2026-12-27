# ANATOMY version (v61): the real forearm muscles, placed from the model's own muscle map for this camera (rig/tc_id.png). Whole forearm, clean edges, no fading.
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
# ---- real layout. Every border between two muscles is one curve through the same 8 stations: 3 near the elbow crease, then s=.2 .4 .6 .8 1.0 1.15 along the arm (v: 0 lower edge, 1 upper edge). Points are +400,+380 in the shot.
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CSP
SEC=[((485,582),(641,386)),((416,495),(531,351)),((339,416),(433,298)),((257,345),(337,245)),((182,267),(245,186)),((120,216),(180,138))]
def bor(el,v): P_=[np.array(p,float) for p in el]+[np.array(a,float)+(np.array(b,float)-np.array(a,float))*q for (a,b),q in zip(SEC,v)]; P_=np.array(P_)+[400,380]; k=np.arange(len(P_)); f=[PC(k,P_[:,0]),PC(k,P_[:,1])]; return lambda t:np.stack([f[0](t),f[1](t)],-1)
T_e=[(912,508),(808,437),(722,406)]
b1=bor(T_e,(1.03,1.02,.80,.68,.62,.60)); b0=bor(T_e,(1.03,1.03,.92,.85,.81,.80)); top=bor(T_e,(1.03,1.06,1.10,1.10,1.10,1.10))
b2=bor([(880,572),(765,558),(680,535)],(.45,.39,.38,.44,.49,.50)); b3=bor([(800,618),(700,630),(612,600)],(.27,.27,.28,.35,.41,.43)); b4=bor([(750,645),(668,646),(590,622)],(.15,.15,.16,.23,.29,.31)); b5=bor([(735,652),(650,652),(568,630)],(.05,-.03,-.08,-.08,-.08,-.08)); bot=bor([(738,676),(640,672),(540,655)],(-.10,-.10,-.10,-.10,-.10,-.10))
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
    c_.restore(); q=np.linspace(m.a,m.b,200); pr=np.interp(q,[0,red1-.6,red1+.8,8],[1,1,.6,.6]); [line(f(q),6.6,INK,1,tuple(pr)) for f in(m.l,m.h)]
muscle(Mus(b0,top),6.2,.6,5.,.4,-.6)                                            # flexor carpi radialis
muscle(Mus(b1,b0),6.4,.6,5.,.6)                                                 # flexor digitorum superficialis
muscle(Mus(bot,b5,0,4.2),4.2,.6,1.8,.5)                                         # anconeus
muscle(Mus(b4,b3),5.8,.7,3.2,.8)                                                # extensor carpi radialis brevis
muscle(Mus(b3,b2),5.25,.95,2.4,1.)                                               # extensor carpi radialis longus
muscle(Mus(b2,b1),5.35,1.35,2.6,1.2,-.5)                                         # brachioradialis
# the two thumb muscles wrap obliquely over the wrist tendons
def cross(v0,v1,w0,t0=5.05,t1=7.75):
    q=np.linspace(0,1,60); sec=lambda t,v:b_at(t,v); C_=np.array([sec(t0+(t1-t0)*x,v0+(v1-v0)*x**1.15) for x in q]); T=np.gradient(C_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.stack([T[:,1],-T[:,0]],1); N_*=np.sign((N_@np.array([.622,-.783])).mean()); hw=w0*np.interp(q,[0,.12,.4,.7,1],[.5,.8,1,.7,.42])[:,None]
    c_.save(); path(np.concatenate([C_-N_*hw,(C_+N_*hw)[::-1]])); c_.clip(); poly(np.concatenate([C_-N_*hw,(C_+N_*hw)[::-1]]),IV); k=40; poly(np.concatenate([(C_-N_*hw)[:k],(C_+N_*hw)[:k][::-1]]),RED); poly(np.concatenate([(C_-N_*hw)[:k],(C_-N_*hw*.35)[:k][::-1]]),DK); [line((C_+N_*hw*g_)[k-9:k+int(4+6*rr.rand())],5,RED if g_>-.4 else DK,1,(1,1,.8,0)) for g_ in np.linspace(-.9,.9,8)]
    for v in(-.1,.35,.6): line((C_+N_*hw*v)[4:40],3.4 if v>0 else 2.2,LT if v>0 else DK2,.9,(0,1,1,0))
    c_.restore(); [line(C_+N_*hw*g_,5.4,INK,1,(1,1,.7)) for g_ in(-1,1)]
_lo,_hi=bor([(706,672),(640,672),(540,655)],(0,)*6),bor(T_e,(1,)*6)
b_at=lambda t,v:(_lo(np.array([t]))*(1-v)+_hi(np.array([t]))*v)[0]
cross(-.10,.70,15.,4.5,8.6); cross(.03,.86,15.,4.5,8.6); muscle(Mus(b5,b4),6.3,.7,3.2,.7)
# clean ends: the crease at the elbow, one soft curve at the wrist
EDG=[(884,484),(872,522),(838,564),(790,603),(745,633),(705,651),(684,668)]; WR=[(176,120),(166,160),(150,196),(122,236)]
cv_=lambda P_:(lambda k,A_:np.stack([CSP(k,A_[:,j])(np.linspace(0,len(k)-1,80)) for j in(0,1)],-1))(np.arange(len(P_)),np.array(P_,float)+[400,380])
WC,EC=cv_(WR),cv_(EDG); c_.set_operator(cairo.OPERATOR_CLEAR); path(np.concatenate([EC,np.array([(684,760),(1000,760),(1000,430),(884,430)])+[400,380]])); c_.fill(); c_.set_operator(cairo.OPERATOR_OVER); line(EC,8.5,INK,1,(.9,1,1,1,.8)); c_.arc(EC[0,0],EC[0,1],3.9,0,7); c_.set_source_rgba(*rgb_(INK),1); c_.fill(); line(b1(np.linspace(.50,2.4,60)),8.5,INK,1,(1,1,.9))
wm=np.zeros((hh,ww),np.uint8); cv2.fillPoly(wm,[np.round(np.concatenate([WC,np.array([(80,300),(60,900),(1400,900),(1400,-200),(300,-200)])+[400,380]])).astype(np.int32)],255,cv2.LINE_AA); line(WC,7.5,INK,1,(1,1))
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); paint_=np.zeros((hh,ww,3),np.float32); cov=np.zeros((hh,ww),np.float32); cov[by0:by1,bx0:bx1]=I_[...,3]/255; paint_[by0:by1,bx0:bx1]=I_[...,:3]
# the skin fades into it in brush strokes, with a warm flush around, so there is no cut edge
N=rng.randn(420,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=3.,sigmaY=1.3); N/=N.std(); nz=cv2.remap(N,(np.clip(s+.2,0,1.5)*26).astype(np.float32),(np.clip(u,0,1)*120).astype(np.float32),cv2.INTER_CUBIC)
up_=fg&(s<.25)&(s>-.6)&(r<hi+4)&(r>lo-60); MM=cv2.dilate(M.astype(np.uint8),np.ones((13,13)))>0; crs=np.interp(np.mgrid[0:hh,0:ww][0],[780,812,893,956,1000,1060],[1312,1300,1269,1225,1188,1120]); AR=g(cv2.dilate(np.isin(idx,[ids.index(n)+1 for n in ids if 'eft' in n and any(q in n for q in('carpi','brachiorad','digitorum','pollicis','anconeus','digiti minimi','triceps','brachialis','pronator')) and 'foot' not in n]+[ids.index('HandMergedL')+1]).astype(np.uint8),np.ones((3,3))),.8); YY_,XX_=np.mgrid[0:hh,0:ww]; AR=np.where((XX_>1085)&(YY_<1056),1.,AR); AR=np.minimum(AR,cv2.dilate(wm,np.ones((7,7)))/255.); W1=1.; wa=cov*AR*W1
sh_=np.clip(nbL/np.maximum(cv2.GaussianBlur(nbL,(0,0),60),1),.72,1.12) if 0 else 1.
flz=g(cov*AR*(s<.35),30); flush=np.clip(flz*2.0,0,1)*(1-wa)*g((al>.9)&(L>45),2)*0.; o=col*(1-flush[...,None])+(col*np.array([.60,.68,1.02],np.float32))*flush[...,None]             # warm glow on the skin round it
Ls=g(np.where(M|up_,L,0),16)/np.maximum(g(M|up_,16),1e-3); k_=np.clip((.12-s)/.30,0,1)*.55; tone_=np.ones_like(s)                                                  # near the skin it takes on the arm's own light and shade
o=o*(1-wa[...,None])+paint_*(AR*W1)[...,None]
edge=np.clip(.97+.03*np.minimum(cv2.distanceTransform((al>.5).astype(np.uint8),2,5),26)/26,0,1); o=o*(1-wa[...,None])+o*(edge*wa)[...,None]                                       # the arm turns away at its edges
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.6-g(db,1.3),0,1)*(al>.02)*np.clip(g((cv2.dilate((AR>.5).astype(np.uint8),np.ones((9,9)))>0)&(wm>0)&(XX_>545),2)*2.2,0,1)); col=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]
