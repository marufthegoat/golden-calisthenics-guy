# forearm cutaway: muscle bundles run along the arm in its own coordinates (u = elbow..wrist, angle round the arm). No border: the arm outline is the edge, and each bundle tapers to a point under the skin.
import numpy as np,cv2
RED=dict(m='#c92f2b',md='#8d1c20',mdd='#5d1016',ml='#e8695a',gap='#2a0a0d',t='#efe3d6',td='#cdb5a6',tdd='#a08478')
EDG=np.array([-80,-42,-6,30,80,112,146,190.]); TN=[.60,.54,.58,.62,.52,.58,.54]
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def cutaway(z,a,skin,K,H,W,c,fill,edge,path,TOT,cv,up_,OW,PAL,iso,tidy,g):
    PAL.update(RED); q=z['geo'][0]; e,w,M=q[:3],q[3:6],q[6:15].reshape(3,3); d=w-e; L=np.linalg.norm(d); d=d/L; r=z['pr']-e; u=r@d/L; A=(np.degrees(np.arctan2(r@M[:,0],r@M[:,2]))+100)%360-100
    P=skin&(a[...,1]>.5)&(z['pr'][...,0]>.12)&(u>-.12)&(u<1.12)&(np.linalg.norm(r-(r@d)[...,None]*d,axis=-1)<.09); big=-1.
    def ex(f):                                # carry values a few pixels past the arm so shapes run cleanly under the outline
        w_=g(P,3.0*K); return np.where(P,f,g(np.where(P,f,0),3.0*K)/np.maximum(w_,1e-4))
    F={k:np.full((H,W),big,np.float32) for k in('in','md','ml','t','td','gap')}; uu=u
    # one opening for the whole forearm: a smooth slanted edge below the elbow, long shallow points into the wrist
    lo_=.0; ph=np.interp(A,EDG,np.arange(len(EDG))); fr=np.abs((ph%1)-.5)*2; hi_=1.10-.13*fr**1.2-.10*ss((25-A)/40); lo_=lo_+.045+.030*np.cos(np.radians(A-20))+.055*fr
    F['in']=np.minimum(uu-lo_,hi_-uu)*110.
    for i in range(len(EDG)-1):
        lo,hi=EDG[i],EDG[i+1]; b=P&(A>=lo-3)&(A<=hi+3); s=(A-(lo+hi)/2)/((hi-lo)/2); hw=(hi-lo)/2*np.pi/180*.040/.0022
        def put(k,f): F[k]=np.where(b,np.maximum(F[k],f),F[k])
        put('gap',(np.abs(s)-(.90-.10*ss((uu-.45)/.5)))*hw)
        put('md',(-s-.10)*hw)
        put('ml',(.13*np.sqrt(np.clip(np.minimum((uu-.18)/.16,(.55-uu)/.20),0,1))-.02-np.abs(s-.40))*hw)
        tw=.66*ss((uu-TN[i]+.06)/.50)**.8; t=np.where(uu>TN[i]-.06,tw-np.abs(s),-1)*hw; put('t',t); put('td',np.minimum(t,(-s-.10)*hw))
    inn=P&(F['in']>0); T=up_(TOT); sh=T<-.02; dp=T<-.33
    R=lambda f,am=30,s=.8:tidy(iso(g(ex(f),s),0,am*K*K),1.0,.7*K,.5)
    REG=tidy([q for q in iso(g(ex(np.clip(F['in'],-4,4)),1.0),0,300*K*K)],1.2,.9*K,.5); PM=tidy(iso(g(P,1.0),.5,60),1.0,.7*K,.5)
    c.save(); path(PM); c.clip(); edge(REG,2.6*K); c.save(); path(REG); c.clip()
    fill(REG,'m'); fill(R(np.clip(F['md'],-4,4)),'md'); fill(R(np.clip(F['ml'],-4,4)),'ml')
    SH=R(np.where(sh,3.,-3.),200,3.0*K); DP=R(np.where(dp,3.,-3.),400,4.0*K)
    c.save(); path(SH); c.clip(); fill(REG,'md'); fill(R(np.clip(F['md'],-4,4)),'mdd'); c.restore()
    fill(R(np.clip(F['t'],-4,4),12),'t'); fill(R(np.clip(F['td'],-4,4),12),'td'); c.save(); path(SH); c.clip(); fill(R(np.clip(F['t'],-4,4),12),'td'); fill(R(np.clip(F['td'],-4,4),12),'tdd'); c.restore()
    fill(R(np.clip(F['gap'],-4,4),20,.7),'gap'); c.restore(); c.restore(); return inn

def fields(V,geo,arm):                        # the same bundles as plain numbers per 3D point (positive = inside), for the character file
    e,w,M=geo[0],geo[1],geo[2]; d=w-e; L=np.linalg.norm(d); d=d/L; r=V-e; uu=r@d/L; A=(np.degrees(np.arctan2(r@M[:,0],r@M[:,2]))+100)%360-100
    P=(arm>.5)&(V[:,0]>.12)&(uu>-.12)&(uu<1.15)&(np.linalg.norm(r-(r@d)[:,None]*d,axis=1)<.09); F={k:np.full(len(V),-9.) for k in('in','md','ml','t','td','gap')}
    ph=np.interp(A,EDG,np.arange(len(EDG))); fr=np.abs((ph%1)-.5)*2; hi_=1.10-.13*fr**1.2-.10*ss((25-A)/40); lo_=.045+.030*np.cos(np.radians(A-20))+.055*fr; F['in']=np.where(P&(A<EDG[-1])&(A>EDG[0]),np.minimum(uu-lo_,hi_-uu)*110,-9)
    for i in range(len(EDG)-1):
        lo,hi=EDG[i],EDG[i+1]; b=P&(A>=lo-3)&(A<=hi+3); s=(A-(lo+hi)/2)/((hi-lo)/2); hw=(hi-lo)/2*np.pi/180*.040/.0022
        def put(k,f): F[k]=np.where(b,np.maximum(F[k],f),F[k])
        put('gap',(np.abs(s)-(.90-.10*ss((uu-.45)/.5)))*hw); put('md',(-s-.10)*hw); put('ml',(.13*np.sqrt(np.clip(np.minimum((uu-.18)/.16,(.55-uu)/.20),0,1))-.02-np.abs(s-.40))*hw)
        tw=.66*ss((uu-TN[i]+.06)/.50)**.8; t=np.where(uu>TN[i]-.06,tw-np.abs(s),-1)*hw; put('t',t); put('td',np.minimum(t,(-s-.10)*hw))
    return F
