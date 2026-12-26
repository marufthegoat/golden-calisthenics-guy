# a chain coiled round the forearm and a padlock hanging from it. Links are laid on the arm as if it were round, so they turn away at its edges. Run inside thumb_a.py after muscle_paint.py
import cairocffi as cairo
ZC=3; sc_=cairo.ImageSurface(cairo.FORMAT_ARGB32,ww*ZC//1,hh*ZC//1); k_=cairo.Context(sc_); k_.scale(ZC,ZC); k_.set_line_join(1); RG=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5)); INKC='#0e0a0c'
ST_,SD_,SL_,SS_='#a7b4c5','#637084','#f0f5fa','#38414f'
WR=[tuple(v) for v in eval(os.environ.get('WRAPS','[(.30,.05),(.535,.05),(.775,.05)]'))]; LL,LW,WI=[float(v) for v in os.environ.get('LINK','69,46,14.5').split(',')]
def onarm(sk,tl,a,b,Rp,lift=1.10):                                             # a: distance round the arm, b: distance along it
    th=np.asarray(a)/Rp; o=np.clip(th,-1.40,1.40); s_=sk+tl*o/1.57-.028*np.cos(o)+np.asarray(b)/Lx; return XY0(s_,.5+.5*lift*np.sin(o))
def stad(L,W,n=16): t=np.linspace(-np.pi/2,np.pi/2,n); r=W/2; h=L/2-r; e_=np.linspace(-h,h,8); return np.concatenate([np.c_[h+r*np.cos(t),r*np.sin(t)],np.c_[e_[::-1],np.full(8,r)],np.c_[-h-r*np.cos(t[::-1])*1.,r*np.sin(t[::-1])][:],np.c_[e_,np.full(8,-r)]])
def path_(P): k_.move_to(*P[0]); [k_.line_to(*p) for p in P[1:]]; k_.close_path()
def ringfill(O,I,c,lw=0): k_.set_fill_rule(1); path_(O); path_(I); k_.set_source_rgb(*RG(c)); k_.fill(); k_.set_fill_rule(0); [(path_(q),k_.set_source_rgb(*RG(INKC)),k_.set_line_width(lw),k_.stroke()) for q in(O,I) if lw]
def link(f,face,dk=0.):                                                         # f maps flat link coordinates to the picture
    m=lambda P:f(P[:,0],P[:,1])
    if face:
        O,I=stad(LL,LW),stad(LL-2*WI,LW-2*WI); ringfill(m(O),m(I),ST_,4.4)
        O2,I2=stad(LL-3,LW-3),stad(LL-2*WI+3,LW-2*WI+3)
        k_.save(); k_.set_fill_rule(1); path_(m(O2)); path_(m(I2)); k_.clip(); k_.set_fill_rule(0)
        path_(m(np.array([[-LL,-LW*.9],[LL,-LW*.9],[LL,-LW*.5+WI*.52],[-LL,-LW*.5+WI*.52]]))); k_.set_source_rgb(*RG(SD_)); k_.fill(); path_(m(np.array([[-LL,LW*.5-WI*1.05],[LL,LW*.5-WI*1.05],[LL,LW*.5-WI*.62],[-LL,LW*.5-WI*.62]]))); k_.set_source_rgb(*RG(SD_)); k_.fill()
        path_(m(np.array([[-LL*.36,LW*.5-WI*.46],[LL*.30,LW*.5-WI*.46],[LL*.24,LW*.5-WI*.18],[-LL*.30,LW*.5-WI*.18]]))); k_.set_source_rgb(*RG(SL_)); k_.fill(); path_(m(np.array([[-LL*.30,-LW*.5+WI*.62],[LL*.22,-LW*.5+WI*.62],[LL*.18,-LW*.5+WI*.84],[-LL*.24,-LW*.5+WI*.84]]))); k_.set_source_rgb(*RG(SL_)); k_.fill(); k_.restore()
    else:
        w=WI*1.22; O=stad(LL*.98,w); path_(m(O)); k_.set_source_rgb(*RG(ST_)); k_.fill_preserve(); k_.set_source_rgb(*RG(INKC)); k_.set_line_width(4.4); k_.stroke()
        k_.save(); path_(m(stad(LL*.98-3.2,w-3.2))); k_.clip(); path_(m(np.array([[-LL,-w],[LL,-w],[LL,-w*.12],[-LL,-w*.12]]))); k_.set_source_rgb(*RG(SD_)); k_.fill(); path_(m(np.array([[-LL*.30,w*.14],[LL*.26,w*.14],[LL*.22,w*.32],[-LL*.26,w*.32]]))); k_.set_source_rgb(*RG(SL_)); k_.fill(); k_.restore()
PT=LL-WI*1.9                                                                    # centre to centre
ends=[]
for sk,tl in WR:
    Rp=np.linalg.norm(XY0(np.array([sk]),np.array([1.]))-XY0(np.array([sk]),np.array([0.])))/2*1.045; n=int(np.ceil(1.4*Rp/PT))+1
    for face in(1,0):
        for i in range(-n,n+1):
            if (i%2==0)!=bool(face) or abs(i*PT)>1.36*Rp: continue
            link(lambda a,b,i=i:onarm(sk,tl,i*PT+a,b,Rp),face)
    ends.append((sk,tl,Rp))
sc_.flush(); rd_=lambda:cv2.resize(np.frombuffer(bytes(sc_.get_data()),np.uint8).reshape(hh*ZC,sc_.get_stride()//4,4)[:,:ww*ZC],(ww,hh),interpolation=cv2.INTER_AREA).astype(np.float32)
CH=rd_(); ca=CH[...,3]/255; armM=g((al>.5)&(db>3),1.)
sh1=np.clip(g(np.roll(ca,(13,3),(0,1)),5)*1.15,0,1)*armM*.62; sh2=np.clip(g(ca,3.2)*1.5,0,1)*armM*.55; col=col*(1-np.maximum(sh1,sh2)[...,None])+hx('#1a0508')*np.maximum(sh1,sh2)[...,None]        # it presses into the muscle
dth=np.clip((r-(lo+hi)/2)/np.maximum((hi-lo)/2,1),-1.1,1.1); shade_=np.clip(1.02-.42*np.clip(-dth-.15,0,1)**1.3-.25*np.clip(dth-.8,0,1),.5,1)                                              # and shares the arm's light
col=col*(1-ca[...,None])+CH[...,:3]*shade_[...,None]; al=np.maximum(al,ca)
# ---- padlock, hanging straight down from the middle turn
k_.save(); k_.set_operator(cairo.OPERATOR_CLEAR); k_.paint(); k_.restore(); sk,tl,Rp=ends[int(os.environ.get('LOCKON','1'))]; top=onarm(sk,tl,-1.30*Rp,0.,Rp).reshape(2); U_=float(os.environ.get('LOCK','1.0')); an=np.radians(float(os.environ.get('TILT','7'))); Rm=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); lm=lambda P:np.atleast_2d(np.array(P,float))*U_@Rm+top
def rr_(x0,y0,x1,y1,r): t=np.linspace(0,np.pi/2,10); return np.concatenate([np.c_[x1-r+r*np.sin(t),y0+r-r*np.cos(t)],np.c_[x1-r+r*np.cos(t),y1-r+r*np.sin(t)],np.c_[x0+r-r*np.sin(t),y1-r+r*np.cos(t)],np.c_[x0+r-r*np.cos(t),y0+r-r*np.sin(t)]])
def shp_(P,c,lw=0): path_(lm(P)); k_.set_source_rgb(*RG(c)); (k_.fill_preserve(),k_.set_source_rgb(*RG(INKC)),k_.set_line_width(lw),k_.stroke()) if lw else k_.fill()
def clipd(P,Q,c): k_.save(); path_(lm(P)); k_.clip(); shp_(Q,c); k_.restore()
t=np.linspace(np.pi,2*np.pi,40); so,si=48,29; arc=lambda R_:np.c_[R_*np.cos(t),44+R_*np.sin(t)*1.05]; SH_=np.concatenate([[[-so,104]],arc(so),[[so,104],[si,104]],arc(si)[::-1],[[-si,104]]]); shp_(SH_,'#9aa7b8',6.5)
clipd(SH_,np.concatenate([[[-si-7,110]],arc(si+7),[[si+7,110],[si-3,110]],arc(si-3)[::-1],[[-si+3,110]]]),'#5a6576'); clipd(SH_,np.concatenate([arc(so-4)[3:24],arc(so-9)[3:24][::-1]]),'#edf2f7')
BD=rr_(-80,88,80,222,20); shp_(BD,'#eeb02f',7.5); clipd(BD,[[-90,190],[90,190],[90,240],[-90,240]],'#b9741a'); clipd(BD,[[52,70],[90,70],[90,240],[52,240]],'#c98620'); clipd(BD,[[52,190],[90,190],[90,240],[52,240]],'#945812')
clipd(BD,rr_(-68,98,44,110,6),'#ffe08a'); clipd(BD,rr_(-70,98,-60,176,5),'#ffe08a'); shp_(BD,'#eeb02f',0) if 0 else (path_(lm(BD)),k_.set_source_rgb(*RG(INKC)),k_.set_line_width(7.5),k_.stroke())
a_=np.linspace(0,2*np.pi,40); kh=np.concatenate([np.c_[-8+17*np.sin(np.linspace(-2.65,2.65,40)),142-17*np.cos(np.linspace(-2.65,2.65,40))],[[6,186],[-22,186]]]); shp_(np.c_[-8+31*np.cos(a_),154+38*np.sin(a_)],'#d2921f'); shp_(kh,INKC)
sc_.flush(); LK=rd_(); la=LK[...,3]/255; cut=np.ones_like(la)
# the shackle goes through the chain: its top sits behind the arm-side link
fr=ca*np.clip((np.mgrid[0:hh,0:ww][0]*-1.+top[1]+6)/6+.5,0,1); la2=la*(1-fr); ls=np.clip(g(np.roll(la,(10,-8),(0,1)),9)*.9,0,1)*g((al>.6)&(ca<.5),1.)*.45; col=col*(1-ls[...,None])+hx('#1a0508')*ls[...,None]
col=np.where((al<.02)[...,None],0,col); num=col*(al*(1-la2))[...,None]+LK[...,:3]*(la2/np.maximum(la,1e-3))[...,None]; al=al*(1-la2)+la2; col=num/np.maximum(al,1e-3)[...,None]
