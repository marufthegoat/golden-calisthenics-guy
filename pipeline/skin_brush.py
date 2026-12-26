# skin in the same hand as the muscle: clean shapes of shade with a crisp edge, and tapered ink strokes that follow the muscles. Run inside thumb_a.py before the muscle
import cairocffi as cairo
L0=col.mean(2).astype(np.float32); hr_=np.isin(idx,[i+1 for i,k in enumerate(ids) if k.startswith(('Hair','Eye','Shorts','Waist'))]); warm=(col[...,2]-col[...,0])>14; SKN=fg&~hr_&(warm|(L0<80)); ink0=np.clip((92-L0)/46,0,1)*SKN; ok_=(SKN&(L0>98)&warm).astype(np.float32)
def fillb(a,sg): return g(a*ok_,sg)/np.maximum(g(ok_,sg),1e-3)
xx_=np.mgrid[0:hh,0:ww][1]; hand_=np.clip((620-xx_)/60.,0,1)
Ls=np.where(g(ok_,3)>.2,fillb(L0,6.5)*(1-hand_)+fillb(L0,3.)*hand_,fillb(L0,16)); T_=[(0,'#8d5039'),(127,'#b9785a'),(160,'#dda37e'),(188,'#f5cda8')]
Yb,Xb=np.mgrid[0:hh,0:ww].astype(np.float32)
for cx_,cy_,ra,rb,lo_v in((1257,598,125,80,134),(1526,705,100,52,136),(1344,717,95,66,196)): z_=np.clip(2.2-2.2*np.hypot((Xb-cx_)/ra,(Yb-cy_)/rb),0,1); Ls=Ls*(1-z_)+np.maximum(Ls,lo_v)*z_       # shadows that read as a bubble or a mouth
def tidy(m,mn):                                                                 # no crumbs: small islands and pinholes go
    m=m.astype(np.uint8)
    for v_ in(1,0):
        n_,lb,sa,_=cv2.connectedComponentsWithStats(((m==v_)&SKN).astype(np.uint8),connectivity=4)
        for q_ in range(1,n_):
            if sa[q_,4]<mn: m[lb==q_]=1-v_
    return np.clip((g(m,3.2)-.5)/.22+.5,0,1)[...,None]
new=np.ones((hh,ww,3),np.float32)*hx(T_[0][1])
for t_,k in T_[1:]: a_=tidy(Ls>t_,900); new=new*(1-a_)+hx(k)*a_
soft_=np.clip((Ls-np.interp(Ls,[90,143,174,200],[110,143,174,200]))/60,-.07,0)[...,None]; new=new*(1+soft_)
ink0=np.clip((g(np.where(SKN,ink0,(L0<110)*1.),.9)-.42)/.7+.5,0,1); w_=(SKN*1.)[...,None]; col=col*(1-w_)+(new*(1-ink0[...,None])+hx('#120907')*ink0[...,None])*w_
# strokes, in final-picture pixels / 1.2549 (points along the line, thickest width)
ST=[l for l in eval(open('strokes.txt').read())]; sfc=cairo.ImageSurface(cairo.FORMAT_ARGB32,ww*2,hh*2); cc=cairo.Context(sfc); cc.scale(2,2)
for k_,(pts,wd,kc,oa) in enumerate(ST):
    p=np.array(pts,float)*1.2549+[-105,90]; t=np.linspace(0,1,len(p)); from scipy.interpolate import CubicSpline as CS; q=CS(t,p)(np.linspace(0,1,50)); T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.stack([-T[:,1],T[:,0]],1)*(np.interp(np.linspace(0,1,50),[0,.35,.6,1],[0,1,.8,0])*wd/2)[:,None]; o_=np.concatenate([q-N_,(q+N_)[::-1]]); cc.move_to(*o_[0]); [cc.line_to(*v) for v in o_[1:]]; cc.close_path(); cc.set_source_rgba(*[int(kc[i:i+2],16)/255 for i in(1,3,5)],oa); cc.fill()
sfc.flush(); z_=np.frombuffer(bytes(sfc.get_data()),np.uint8).reshape(hh*2,sfc.get_stride()//4,4)[:,:ww*2]; z_=cv2.resize(z_,(ww,hh),interpolation=cv2.INTER_AREA).astype(np.float32); m_=g(SKN,1)[...,None]; col=col*(1-z_[...,3:]/255*m_)+z_[...,:3]*m_
col_sk=col.copy()
