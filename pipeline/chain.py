# a chain coiled round the forearm and a padlock hanging from it. Links are laid on the arm as if it were round, so they turn away at its edges. Run inside thumb_a.py after muscle_paint.py
import cairocffi as cairo
ZC=3; sc_=cairo.ImageSurface(cairo.FORMAT_ARGB32,ww*ZC//1,hh*ZC//1); k_=cairo.Context(sc_); k_.scale(ZC,ZC); k_.set_line_join(1); RG=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5)); INKC='#0e0a0c'
ST_,SD_,SL_,SS_='#8c97a6','#4d5665','#d3dbe4','#2f3640'
WR=[tuple(v) for v in eval(os.environ.get('WRAPS','[(.265,.045),(.655,.045)]'))]; LL,LW,WI=[float(v) for v in os.environ.get('LINK','74,50,16.5').split(',')]
# the muscle swells wherever the chain lets it: squeeze at each turn, bulge between them (the picture itself is stretched across the arm)
K1,K2=[v[0] for v in WR]; TL=WR[1][1]; md_,hf_=(lo+hi)/2,np.maximum((hi-lo)/2,1); KM=(K1+K2)/2; WS=float(os.environ.get('SWELL','1.50'))
KP=[(-.30,1.),(-.06,1.),(.05,1.07),(.14,1.20),(K1-.075,1.13),(K1-.040,.97),(K1,.84),(K1+.040,.99),(K1+.082,1.22),(KM-.03,WS),(KM+.04,WS),(K2-.086,1.26),(K2-.040,1.0),(K2,.84),(K2+.040,1.0),(K2+.085,1.26),(K2+.145,1.40),(K2+.22,1.32),(K2+.33,1.10),(1.12,1.),(1.6,1.)]
kf=PI(*zip(*KP)); tt=np.clip((r-md_)/hf_,-1.4,1.4); srel=s-(TL*tt-.02*np.clip(1-tt**2,0,1)); far_=np.clip(2.6-np.abs(r-md_)/hf_,0,1); far_=far_*np.where(r<md_,st01((s-.10)/.14)*.999+.001,1.) if 0 else far_*np.where(r<md_,np.clip((s-.12)/.12,0,1)**1.5,1.); kk=(1+(kf(np.clip(srel,-.29,1.59))-1)*far_).astype(np.float32); rsrc=md_+(r-md_)/kk
mx,my=(X+nx[0]*(rsrc-r)).astype(np.float32),(Y+nx[1]*(rsrc-r)).astype(np.float32); pc=cv2.remap(col*al[...,None],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=np.clip(cv2.remap(al,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1); col=np.clip(pc,0,255)/np.maximum(al,1e-3)[...,None]
vv=(rsrc-md_)/hf_; dn=np.min([np.abs(srel-k) for k in(K1,K2)],0); inz=g((np.abs(vv)<1.02)&(srel>.10)&(srel<.98)&(al>.5),1.5)
gr=np.exp(-(np.maximum(dn-.030,0)/.030)**2)*inz; col=col*(1-.62*gr[...,None])+hx('#3a0409')*(.62*gr)[...,None]                         # dark where it is squeezed
for cs_,am,wz in((KM,1.,1.5),(K2+.15,.9,1.15),(.14,.5,1.)):                                                                    # tight, stretched light on each bulge
    e1=np.clip(1.25-np.hypot((srel-cs_)/(.062*wz),(vv-.36)/.40)+.10*np.sin(vv*46+srel*9),0,1); e1=np.clip((e1-.28)/.30,0,1)*am*inz*np.clip((col[...,2]-120)/70,0,1); col=col*(1-.50*e1[...,None])+hx('#ffb3a2')*(.50*e1)[...,None]
    e1=np.clip(1.25-np.hypot((srel-cs_)/(.036*wz),(vv-.42)/.20)+.12*np.sin(vv*60+srel*14),0,1); e1=np.clip((e1-.35)/.14,0,1)*am*inz*np.clip((col[...,2]-120)/70,0,1); col=col*(1-.62*e1[...,None])+hx('#fff0ea')*(.62*e1)[...,None]
db=cv2.distanceTransform((al>.5).astype(np.uint8),2,5)
def onarm(sk,tl,a,b,Rp,lift=.99):                                             # a: distance round the arm, b: distance along it
    th=np.asarray(a)/Rp; o=np.clip(th,-1.40,1.40); s_=sk+tl*np.sin(o)-.02*np.cos(o)**2+np.asarray(b)/Lx; return XY0(s_,.5+.5*lift*np.sin(o))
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
lip=.0375+.004*np.sin(vv*17); cov_=np.clip((dn-lip)*Lx/1.6+.5,0,1)*g((np.abs(vv)<.93)&(al>.6),1.2); ca_=ca*(1-cov_); col=col*(1-ca_[...,None])+CH[...,:3]*(shade_*(1-cov_))[...,None]; al=np.maximum(al,ca_)
ll=np.clip(2.9-np.abs(dn-lip)*Lx,0,1)*g((np.abs(vv)<.95)&(al>.6),1.2)*(g(ca,6)>.03); col=col*(1-ll[...,None])+hx(INKC)*ll[...,None]; ca=ca_
# ---- padlock, hanging straight down from the middle turn
k_.save(); k_.set_operator(cairo.OPERATOR_CLEAR); k_.paint(); k_.restore(); sk,tl,Rp=ends[1]; a0,b0=[onarm(sk,tl,q*Rp,0.,Rp).reshape(2) for q in(.75,-.75)]; dr=(b0-a0)/np.linalg.norm(b0-a0); an=np.arctan2(-dr[0],dr[1]); top=onarm(sk,tl,float(os.environ.get('LOCKAT','.62'))*Rp,0.,Rp).reshape(2); U_=float(os.environ.get('LOCK','.86')); Rm=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); lm=lambda P:np.atleast_2d(np.array(P,float))*U_@Rm+top
def rr_(x0,y0,x1,y1,r): t=np.linspace(0,np.pi/2,10); return np.concatenate([np.c_[x1-r+r*np.sin(t),y0+r-r*np.cos(t)],np.c_[x1-r+r*np.cos(t),y1-r+r*np.sin(t)],np.c_[x0+r-r*np.sin(t),y1-r+r*np.cos(t)],np.c_[x0+r-r*np.cos(t),y0+r-r*np.sin(t)]])
def shp_(P,c,lw=0): path_(lm(P)); k_.set_source_rgb(*RG(c)); (k_.fill_preserve(),k_.set_source_rgb(*RG(INKC)),k_.set_line_width(lw),k_.stroke()) if lw else k_.fill()
def clipd(P,Q,c): k_.save(); path_(lm(P)); k_.clip(); shp_(Q,c); k_.restore()
t=np.linspace(np.pi,2*np.pi,40); so,si=40,22; arc=lambda R_:np.c_[R_*np.cos(t),40+R_*np.sin(t)*1.05]; SH_=np.concatenate([[[-so,90]],arc(so),[[so,90],[si,90]],arc(si)[::-1],[[-si,90]]]); shp_(SH_,'#8c97a6',6.5)
clipd(SH_,np.concatenate([[[-si-7,100]],arc(si+7),[[si+7,100],[si-3,100]],arc(si-3)[::-1],[[-si+3,100]]]),'#4d5665'); clipd(SH_,np.concatenate([arc(so-4)[3:22],arc(so-9)[3:22][::-1]]),'#d3dbe4')
D3=np.array([13.,11.]); BD=rr_(-62,68,62,172,15); hb=cv2.convexHull(np.float32(np.vstack([BD,BD+D3])))[:,0]; shp_(hb,'#2f3640',7)                                      # thickness of the body
shp_(BD,'#707b8b',5.5); clipd(BD,np.array([[-80,142],[-10,136],[80,118],[80,200],[-80,200]]),'#4d5665'); clipd(BD,np.array([[-80,60],[24,60],[-6,96],[-46,112],[-80,150]]),'#9aa5b4'); clipd(BD,rr_(-53,76,12,83,3.5),'#d3dbe4'); clipd(BD,rr_(-54,76,-47,126,3.5),'#d3dbe4')
for px_,py_ in((-49,158),(49,158),(49,82)): a_=np.linspace(0,2*np.pi,20); shp_(np.c_[px_+4.6*np.cos(a_),py_+4.6*np.sin(a_)],'#2f3640')
a_=np.linspace(0,2*np.pi,40); shp_(np.c_[25*np.cos(a_),120+29*np.sin(a_)],'#3b434f',4); kh=np.concatenate([np.c_[11.5*np.sin(np.linspace(-2.6,2.6,40)),112-11.5*np.cos(np.linspace(-2.6,2.6,40))],[[9,139],[-9,139]]]); shp_(kh,INKC)
sc_.flush(); LK=rd_(); la=LK[...,3]/255
ls=np.maximum(np.clip(g(np.roll(la,(12,5),(0,1)),7)*1.1,0,1)*.6,np.clip(g(la,4)*1.6,0,1)*.6)*g(al>.6,1.); col=col*(1-ls[...,None])+hx('#1a0508')*ls[...,None]
num=col*(al*(1-la))[...,None]+LK[...,:3]; al=al*(1-la)+la; col=num/np.maximum(al,1e-3)[...,None]
