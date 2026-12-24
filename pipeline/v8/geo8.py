# hair, eyes-free face shapes, dumbbells and bench for the v7 look, all as geometry or as signed distances on the skin
import numpy as np
from pose8 import *
from prev import cyl
HS=1.04
KZ=np.array([-.1,0,.45,.9,1.20,1.47,1.95]); FZ=np.array([-.109,0,.500,.985,1.292,1.560,1.560+.48*.93]); W3=lambda p:np.stack([np.asarray(p,float)[...,0]*.94,np.asarray(p,float)[...,1]*.96,np.interp(np.asarray(p,float)[...,2],KZ,FZ)],-1)
C0=np.array([0,.006,1.652]); RR=np.array([.089,.126,.094])
TIPS=[ # tip (x,y,z), base raised towards the crown by, half width, outward bow
 ((.034,-.020,1.794),.0,.036,.0),((.098,.040,1.772),.0,.032,.0),((.016,.100,1.792),.0,.036,.0),((-.090,-.036,1.748),.0,.030,.0),((.108,-.036,1.750),.0,.030,.0),((-.022,-.108,1.752),.0,.032,.0),((-.040,.060,1.782),.0,.032,.0),
 ((.142,.022,1.712),.02,.031,.01),((-.126,.000,1.704),.02,.031,.01),((-.138,.022,1.632),.05,.032,.018),((.122,.040,1.664),.03,.031,.012),((.124,.044,1.598),.06,.030,.018),((-.114,.050,1.592),.06,.030,.018),((.104,-.040,1.706),.03,.030,.012),((-.106,-.052,1.690),.03,.030,.012),
 ((.010,.146,1.770),.01,.036,.0),((.000,.192,1.698),.02,.036,.01),((.070,.150,1.742),.01,.034,.0),((-.068,.152,1.738),.01,.034,.0),((.056,.166,1.652),.04,.034,.012),((-.050,.168,1.650),.04,.034,.012),((.018,.170,1.566),.08,.034,.018),((-.060,.146,1.574),.08,.032,.018),((.082,.124,1.580),.08,.032,.016),((.030,.124,1.514),.10,.032,.012),((-.022,.126,1.502),.11,.032,.012),((.074,.090,1.536),.10,.030,.012),((-.076,.092,1.540),.10,.030,.012),
 ((.098,-.012,1.600),.09,.028,.010),((-.100,-.012,1.606),.09,.028,.010),((.094,.020,1.640),.05,.034,.006),((-.094,.020,1.640),.05,.034,.006),((.050,-.124,1.606),.10,.025,.016),((.008,-.134,1.580),.12,.027,.016),((-.040,-.126,1.600),.10,.025,.016),((-.070,-.104,1.586),.10,.024,.014),((.076,-.092,1.588),.10,.024,.014),((.084,-.052,1.562),.11,.022,.010),((-.086,-.054,1.558),.11,.022,.010),((.028,-.140,1.640),.08,.026,.012),((-.014,-.142,1.650),.07,.026,.012)]
def spike(tip,rise,w,bow,n=16,m=10):
    tip=np.array(tip,float)
    if tip[2]>1.735: u=(tip-C0)/RR; l=np.linalg.norm(u); tip=C0+u/l*(1+(l-1)*.62)*RR
    q=tip+[0,0,rise*1.35]; d=(q-C0)/RR; b=C0+d/np.linalg.norm(d)*RR*.93; b2=b; mid=(b2+tip)/2; o=mid-C0; o/=np.linalg.norm(o); mid=mid+o*(bow*.7+.004); V=[];F=[]
    for i in range(n):
        t=i/(n-1); c=(1-t)**2*b2+2*t*(1-t)*mid+t*t*tip; T=2*(1-t)*(mid-b2)+2*t*(tip-mid); T/=np.linalg.norm(T)+1e-9; r=c-C0-np.array([0,.09,.05])*(abs(T[2])>.6 and tip[2]>1.70); r-=T*(r@T); r/=np.linalg.norm(r)+1e-9; s=np.cross(T,r); k=(1-t)**.95*w*1.32+1e-4
        a=np.linspace(0,2*np.pi,m,endpoint=False); V.append(c+np.cos(a)[:,None]*s*k+np.sin(a)[:,None]*r*k*.55)
    for i in range(n-1):
        for j in range(m): a,b_,c_,d_=i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j; F+=[[a,b_,c_],[a,c_,d_]]
    return np.concatenate(V),np.array(F)
def hair():
    V=[];F=[];o=0; u,v=np.meshgrid(np.linspace(0,2*np.pi,48,endpoint=False),np.linspace(0,np.pi,30),indexing='ij'); P=np.stack([np.cos(u)*np.sin(v),np.sin(u)*np.sin(v),np.cos(v)],-1).reshape(-1,3)*RR+C0
    f=[]
    for i in range(48):
        for j in range(29): a,b,c,d=i*30+j,((i+1)%48)*30+j,((i+1)%48)*30+j+1,i*30+j+1; f+=[[a,d,c],[a,c,b]]
    f=np.array(f); y,z=P[:,1],P[:,2]; ok=(z>1.690)|((y>-.045)&(z>1.640))|((y>.045)&(z>1.585)); f=f[ok[f].all(1)]; V.append(P); F.append(f); o=len(P)
    for t in TIPS: a,b=spike(*t); V.append(a); F.append(b+o); o+=len(a)
    return W3(np.concatenate(V)),np.concatenate(F)
def shorts():
    V=[];F=[];o=0
    def loft(R,n=40):
        nonlocal o
        for (z,cx,cy,a,b) in R:
            t=np.linspace(0,2*np.pi,n,endpoint=False); V.append(np.stack([cx+a*np.sign(np.cos(t))*np.abs(np.cos(t))**.86,cy+b*np.sign(np.sin(t))*np.abs(np.sin(t))**.9,np.full(n,z)],1))
        for i in range(len(R)-1):
            for j in range(n): a,b,c,d=o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j; F.extend([[a,c,b],[a,d,c]])
        o+=len(R)*n
    loft([(1.000,0,.030,.166,.136),(.955,0,.030,.170,.140),(.91,0,.028,.180,.142),(.86,0,.026,.188,.142),(.80,0,.020,.190,.134),(.70,0,.014,.170,.115)])
    return W3(np.concatenate(V)),np.array(F)
# ---- signed distance shapes in the front (x,z) view of the original body; positive inside
def poly_sdf(P,q):
    q=np.asarray(q,float); d=np.full(len(P),1e9); ins=np.zeros(len(P),bool)
    for a,b in zip(q,np.roll(q,-1,0)):
        e=b-a; w=P-a; t=np.clip((w@e)/(e@e+1e-12),0,1); d=np.minimum(d,np.linalg.norm(w-t[:,None]*e,axis=1)); c=(a[1]>P[:,1])!=(b[1]>P[:,1]); ins^=c&(P[:,0]<(b[0]-a[0])*(P[:,1]-a[1])/(b[1]-a[1]+1e-15)+a[0])
    return np.where(ins,d,-d)
def line_sdf(P,q,w,a=.5,b=.5,soft=True):
    q=np.asarray(q,float)
    if soft:                                   # straights with a slightly eased corner
        r=[q[0]]
        for i in range(1,len(q)-1): p0=q[i]+(q[i-1]-q[i])*.28; p1=q[i]+(q[i+1]-q[i])*.28; r+=[(1-t)**2*p0+2*t*(1-t)*q[i]+t*t*p1 for t in np.linspace(0,1,5)]
        q=np.array(r+[q[-1]])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; T=L[-1]; best=np.full(len(P),-1e9); f=lambda x:np.clip(x,0,1)**.8
    for i,(p,r) in enumerate(zip(q,q[1:])):
        e=r-p; ww=P-p; t=np.clip((ww@e)/(e@e+1e-12),0,1); d=np.linalg.norm(ww-t[:,None]*e,axis=1); s=(L[i]+t*(L[i+1]-L[i]))/T; k=w*(1 if not a else .1+.9*f(s/a))*(1 if not b else .1+.9*f((1-s)/b)); best=np.maximum(best,k/2-d)
    return best
