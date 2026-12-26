# open forearm drawn stroke by stroke: plump muscles with hand-drawn fibres, tendons that feather into the red, bone between them, skin that fades in. Run inside thumb_a.py (s along 0 elbow..1.3 wrist, u across 0 bottom..1 top)
import cairocffi as cairo
from scipy.interpolate import PchipInterpolator as PI
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); A=lambda x:np.clip(x,0,1)[...,None]
Lx=np.linalg.norm(w-e); u=np.clip((r-lo)/np.maximum(hi-lo,1),-.2,1.2); Q=np.linspace(-.3,1.35,331); ip=np.clip((e+ax*Lx*Q[:,None]).round().astype(int),0,[ww-1,hh-1]); lo1,hi1=lo[ip[:,1],ip[:,0]],hi[ip[:,1],ip[:,0]]
def XY(sv,uv): sv,uv=np.broadcast_arrays(np.asarray(sv,float),np.asarray(uv,float)); a,b=np.interp(sv,Q,lo1),np.interp(sv,Q,hi1); return e+ax*Lx*sv[...,None]+nx*(a+uv*(b-a))[...,None]
Z=3; bx0,by0,bx1,by1=460,400,1280,1100; BW,BH=(bx1-bx0)*Z,(by1-by0)*Z; sf_=cairo.ImageSurface(cairo.FORMAT_ARGB32,BW,BH); c_=cairo.Context(sf_); c_.scale(Z,Z); c_.translate(-bx0,-by0); c_.set_line_join(1); rr=np.random.RandomState(12)
rgb_=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
def poly(P,k,al_=1.): c_.move_to(*P[0]); [c_.line_to(*q) for q in P[1:]]; c_.close_path(); c_.set_source_rgba(*rgb_(k),al_); c_.fill()
def stroke(S_,U_,wd,k,al_=1.,prof=(0,.5,1,.5,0)):                               # one brush stroke, thin at both ends
    P=XY(S_,U_); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N_=np.stack([-T[:,1],T[:,0]],1)*(np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(prof)),prof)*wd/2)[:,None]; poly(np.concatenate([P-N_,(P+N_)[::-1]]),k,al_)
class Mus:
    def __init__(m,c,hw): m.c,m.h=PI(*zip(*c)),PI(*zip(*hw)); m.a,m.b=hw[0][0],hw[-1][0]
    def U(m,s_,v): return m.c(s_)+m.h(s_)*v
    def region(m,s0,s1,v0=-1,v1=1): q=np.linspace(s0,s1,90); return np.concatenate([XY(q,m.U(q,v0)),XY(q,m.U(q,v1))[::-1]])
    def fib(m,s0,s1,v,wd,k,al_=1.,prof=(0,.6,1,.6,0),bow=0.): q=np.linspace(s0,s1,40); stroke(q,m.U(q,v+bow*np.sin(np.linspace(0,np.pi,40))),wd,k,al_,prof)
INK,RED,DK,DK2,LT,LT2,IV,IV2,IV3='#1c0508','#de4a46','#b02a30','#7d161d','#f47f72','#ffc4b6','#fbefe2','#e3c8b8','#fff8ef'
def muscle(m,red0,red1,big=1.):
    poly(m.region(m.a,m.b),IV); poly(m.region(red0+.03,m.b,-1,-.35),IV2)             # tendon underneath, shaded on its lower side
    for v in np.linspace(-.55,.6,3): m.fib(red1-.05+rr.rand()*.05,m.b,v,1.5,'#c9a494',.8,(0,1,1,.7,.4))
    poly(m.region(red0,red1),RED)
    n=int(46*big)
    for i in range(n):                                                          # the red runs out over the tendon in uneven points, at both ends
        v=-.97+1.94*(i+.5)/n; k=DK if v<-.45 else RED; m.fib(red1-.12,red1+.03+.10*rr.rand()*(1-.5*v*v),v,8.5*big,k,1,(1,1,.9,.45,0)); m.fib(red0-.02-.05*rr.rand(),red0+.10,v,8.5*big,k,1,(0,.5,.9,1,1))
    poly(m.region(red0+.015,red1-.03,-1,-.50),DK); poly(m.region(red0+.05,red1-.08,-1,-.78),DK2,.75)
    for i in range(int(30*big)):                                                # shadow side breaks up into fibres
        v=-.62+.42*rr.rand(); a=red0+.03+rr.rand()*(red1-red0)*.45; m.fib(a,min(a+.18+.25*rr.rand(),red1+.03),v,4.2,DK,.95)
    for i in range(int(34*big)):                                                # fine dark fibres everywhere
        v=-.9+1.8*rr.rand(); a=red0+rr.rand()*(red1-red0)*.6; m.fib(a,min(a+.16+.28*rr.rand(),red1+.05),v,2.0,DK2 if v<-.2 else DK,.85)
    md=red0+(red1-red0)*.46; L_=(red1-red0)
    for i in range(int(20*big)):                                                # light gathers on the bulge
        v=.50+.27*rr.randn()*.9; v=np.clip(v,.02,.88); z_=L_*(.34-.22*abs(v-.45))*(.6+.6*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,5.6*big,LT,.95)
    for i in range(int(8*big)):
        v=np.clip(.50+.15*rr.randn(),.2,.8); z_=L_*.17*(.5+.8*rr.rand()); o_=(rr.rand()-.5)*.10; m.fib(md+o_-z_,md+o_+z_,v,3.6*big,LT2,.95)
    for i in range(int(7*big)): v=-.6+1.3*rr.rand(); m.fib(red1-.10-.06*rr.rand(),red1+.12,v,2.6,IV3,.9)     # and white creeps back into the red
    q=np.linspace(m.a,m.b,120); pr=np.interp(q,[m.a,red0+.05,md,red1,m.b],[.35,.8,1,.7,.45])
    for v in(-1,1): stroke(q,m.U(q,v),(6.4 if v<0 else 4.6)*big**.4,INK,1,tuple(pr))
# deep layer, then bone, then the muscles from back to front
q=np.linspace(-.12,1.30,140); poly(np.concatenate([XY(q,-.03),XY(q,1.03)[::-1]]),'#5a1319'); q=np.linspace(.93,1.30,40); [stroke(np.linspace(.90+.07*rr.rand(),1.30,20),np.full(20,v),9,'#cfa893',1,(0,1,1,1,1)) for v in np.linspace(0,1,34)]
for i in range(70): a=-.1+.75*rr.rand(); v=rr.rand(); stroke(np.linspace(a,a+.3,20),np.full(20,v),2.2,'#8c2329' if i%2 else '#3a090e',.8)
B_=Mus([(.2,.70),(.7,.66),(1.0,.64),(1.32,.62)],[(.2,.07),(.55,.085),(.85,.10),(1.02,.15),(1.12,.19),(1.32,.20)]); poly(B_.region(.2,1.32),'#e3dccf'); poly(B_.region(.2,1.32,-1,-.30),'#b5aca0'); poly(B_.region(.3,1.2,.25,.60),'#f8f4ea')
for v,a in((-.1,.62),(.1,.78),(-.55,.7)): B_.fib(a,a+.24,v,1.8,'#8f867b',.8)
q=np.linspace(.2,1.32,80); [stroke(q,B_.U(q,v),5,INK,1,(1,1,1)) for v in(-1,1)]
muscle(Mus([(-.12,.60),(.12,.60),(.32,.575),(.65,.47),(1.32,.47)],[(-.12,.03),(.05,.10),(.27,.15),(.50,.095),(.68,.045),(1.32,.045)]),-.02,.61,.8)
muscle(Mus([(-.05,.25),(.15,.13),(.35,.105),(.8,.08),(1.32,.12)],[(-.05,.05),(.12,.13),(.34,.175),(.60,.14),(.82,.085),(1.32,.085)]),.04,.77,.85)
muscle(Mus([(-.12,.42),(.12,.38),(.34,.345),(.7,.27),(1.32,.31)],[(-.12,.03),(.06,.125),(.32,.195),(.58,.14),(.80,.065),(1.32,.06)]),-.01,.73,1.)
muscle(Mus([(-.28,.84),(0,.845),(.22,.85),(.6,.90),(1.32,.90)],[(-.28,.05),(-.02,.165),(.20,.215),(.48,.155),(.74,.085),(1.32,.08)]),-.10,.67,1.1)
sf_.flush(); I_=np.frombuffer(bytes(sf_.get_data()),np.uint8).reshape(BH,sf_.get_stride()//4,4)[:,:BW,:3]; I_=cv2.resize(I_,(bx1-bx0,by1-by0),interpolation=cv2.INTER_AREA).astype(np.float32); paint_=np.ones((hh,ww,3),np.float32)*hx('#5a1319'); paint_[by0:by1,bx0:bx1]=I_
# the skin fades into it in brush strokes, with a warm flush around, so there is no cut edge
N=rng.randn(420,60).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=3.,sigmaY=1.3); N/=N.std(); nz=cv2.remap(N,(np.clip(s+.2,0,1.5)*38).astype(np.float32),(np.clip(u,0,1)*410).astype(np.float32),cv2.INTER_CUBIC)
E0=-.055+.34*np.clip(1-u,0,1.1)**2.1; E1=1.12; dd=np.minimum(s-E0,(E1-s)); wa=np.clip((dd+.028*nz)/.030+.2,0,1)*g(M,1.2)
fl_=np.clip(1-np.abs(np.minimum(dd,0))/.16,0,1)**1.6*(dd<.05)*g((al>.9)&(L>45),2)*.42*np.clip(g(M,16)*1.9-.25,0,1)*(u<1.12)*np.where(s>.6,.25,1); o=col*(1-fl_[...,None])+(col*np.array([.62,.66,1.02],np.float32))*fl_[...,None]
o=o*(1-wa[...,None])+paint_*wa[...,None]
edge=np.clip(.84+.16*np.minimum(cv2.distanceTransform((al>.5).astype(np.uint8),2,5),26)/26,0,1); o=o*(1-wa[...,None])+o*(edge*wa)[...,None]                                       # the arm turns away at its edges
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.6-g(db,1.3),0,1)*(al>.02)*g(M&(s>-.1)&(s<1.2),3)); col=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]
