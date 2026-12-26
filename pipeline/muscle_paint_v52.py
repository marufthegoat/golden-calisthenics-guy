# the forearm IS muscle: five real muscles that swell, taper and turn into tendons, edge to edge, in his own ink and light. Run inside thumb_a.py (needs M, s along 0 elbow..1.3 wrist, u across 0 bottom..1 top)
ramp=lambda A,x:np.stack([np.interp(x,[a for a,_ in A],[hx(q)[j] for _,q in A]) for j in range(3)],-1).astype(np.float32); A=lambda x:np.clip(x,0,1)[...,None]
Lx=np.linalg.norm(w-e); WD=np.maximum(hi-lo,1); u=np.clip((r-lo)/WD,-.2,1.2); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
cuff=lambda x0,k:x0+k*(1-(2*np.clip(u,0,1)-1)**2); E0,E1=-.045+.33*np.clip(1-u,0,1.1)**2.1+.05*np.clip(u,0,1)**6,cuff(1.10,.05); win=M&(s>E0)&(s<E1)
# name: where its middle runs (s,u), half width (s,w), where the red ends and the tendon starts, drawn first to last
MUS=[('ulnaris',[(-.1,.20),(.25,.08),(.7,.08),(1.0,.11),(1.3,.14)],[(-.1,.07),(.10,.13),(.35,.165),(.65,.15),(.9,.12),(1.3,.12)],.86),
 ('superficialis',[(-.1,.34),(.30,.31),(.7,.33),(1.3,.40)],[(-.1,.07),(.15,.12),(.42,.155),(.70,.14),(.95,.115),(1.3,.115)],.80),
 ('deep',[(-.1,.60),(.4,.66),(.8,.66),(1.3,.70)],[(-.1,.08),(.2,.11),(.55,.13),(.8,.11),(1.0,.10),(1.3,.10)],.84),
 ('palmaris',[(-.1,.44),(.25,.475),(.6,.50),(1.3,.55)],[(-.1,.06),(.12,.10),(.28,.125),(.48,.085),(.62,.045),(1.3,.045)],.52),
 ('radialis',[(-.1,.54),(.28,.655),(.7,.68),(1.3,.68)],[(-.1,.06),(.12,.105),(.32,.135),(.55,.10),(.74,.055),(1.3,.055)],.64),
 ('brachio',[(-.1,.84),(.22,.875),(.6,.905),(1.0,.91),(1.3,.90)],[(-.1,.17),(.12,.19),(.30,.18),(.55,.145),(.78,.12),(1.3,.12)],.74)]
from scipy.interpolate import PchipInterpolator as PI
sc=np.clip(s,-.1,1.3); f=lambda pts:PI(*zip(*pts))(sc).astype(np.float32); D='#57090f'; paint_=np.ones((hh,ww,3),np.float32)*hx('#6b1117'); lit_=np.clip(g(np.where(M,L,0),9)/np.maximum(g(M,9),1e-3),60,215); lit_=(lit_-138)/75       # his own light on the arm
N=rng.randn(900,90).astype(np.float32); N=cv2.GaussianBlur(N,(0,0),sigmaX=11,sigmaY=2.2); N/=N.std()
for k,(nm_,cp,wp,te) in enumerate(MUS):
    cu,hw=f(cp),f(wp); v=(u-cu)/hw; dpx=(1-np.abs(v))*hw*WD                                  # distance to its edge in pixels
    round_=np.sin(np.clip(v,-1,1)*1.45); fib=cv2.remap(N,((sc+.1)/1.4*88).astype(np.float32),((np.clip(v,-1,1)+1)*.5*(150+hw*900)+k*37).astype(np.float32),cv2.INTER_CUBIC)
    val=.50+.30*round_+.17*lit_+.10*(u-.5)+.026*fib*np.clip(1-np.abs(v)*.6,0,1)
    sf=lambda x,a:np.clip((x-a)/.055+.5,0,1)[...,None]
    c_=hx('#7d1318')*np.ones((hh,ww,3),np.float32); c_=c_*(1-sf(val,.30))+hx('#b3262a')*sf(val,.30); c_=c_*(1-sf(val,.50))+hx('#d6413a')*sf(val,.50); c_=c_*(1-sf(val,.735))+hx('#ef7260')*sf(val,.735); c_=c_*(1-sf(val,.90)*.8)+hx('#ffab98')*sf(val,.90)*.8
    tv=.55+.34*round_+.15*lit_; t_=hx('#a8756a')*np.ones((hh,ww,3),np.float32); t_=t_*(1-sf(tv,.36))+hx('#dcb3a2')*sf(tv,.36); t_=t_*(1-sf(tv,.66))+hx('#f6dccb')*sf(tv,.66)
    tongue=te+.17*(1-np.abs(v)**1.5)-.02+.0015*fib; m_=np.clip((s-tongue)/.016+.5,0,1)[...,None]; c_=c_*(1-m_)+t_*m_                    # the red ends in a point that lies on the tendon
    hair_=np.clip((np.abs(fib)-1.55)/.25,0,1)*(np.abs(v)<.8)*np.clip((s-.03)/.1,0,1)*.16*(fib<0); c_=c_*(1-hair_[...,None]*(1-m_))+hx(D)*hair_[...,None]*(1-m_)
    ln=np.interp(s,[-.1,.05,.35,.7,1.0,1.3],[1.5,2.6,4.2,3.4,2.4,2.0]); al_=np.clip(dpx+.5,0,1)[...,None]; ink_=np.clip(ln-dpx,0,1)[...,None]; c_=c_*(1-ink_)+hx('#240307')*ink_; paint_=paint_*(1-al_)+c_*al_
# skin closes over it at both ends: his own line, and a soft shade where it goes under
de=np.minimum(s-E0,E1-s)*Lx; paint_*=np.clip(.45+de/34,0,1)[...,None]; wa=g(win,.8)[...,None]; o=col*(1-wa)+paint_*wa
line=np.clip(2.9-np.abs(np.where(np.abs(s-E0)<np.abs(s-E1),s-E0,s-E1))*Lx,0,1)*g(M,1.2); o=o*(1-line[...,None])+hx('#120907')*line[...,None]
db=cv2.distanceTransform(((al>.5)).astype(np.uint8),2,5); keepi=np.clip((95-L)/55,0,1)*(db<6)*g(M,2); keepi=np.maximum(keepi,np.clip(5.4-g(db,1.3),0,1)*(al>.02)*g(win,3)); o=o*(1-keepi[...,None])+hx('#120907')*keepi[...,None]; col=o          # the outline of the arm stays
