# Clean vector redraw of the old gold thumbnail pose. The silhouette comes straight from the original part-ID mask; nothing is re-posed.
# python3 redraw41.py out.png alpha.png   (reads the saved passes dg, dg_id, dr_E in renders/base)
import sys,json,cv2,numpy as np,cairocffi as cairo
from skimage.measure import find_contours
B='/home/claude/repo/renders/base/'; H=W=3200
col=cv2.imread(B+'dg.png').astype(np.float32)[...,::-1]; red=cv2.imread(B+'dr_E.png').astype(np.float32)[...,::-1]; idm=cv2.imread(B+'dg_id.png').astype(int); N=json.load(open(B+'dg_ids.json'))
idx=np.round((idm[...,2]-4)/8).astype(int)+32*np.round((idm[...,1]-4)/8).astype(int); idx[idm.sum(2)<8]=0; idx[(idx<0)|(idx>len(N))]=0
sel=lambda f:np.isin(idx,[i+1 for i,n in enumerate(N) if f(n)])
hair=sel(lambda n:n.startswith('Hair')); shorts=sel(lambda n:n.startswith('Shorts') or n=='Waistband'); band=sel(lambda n:n=='Waistband'); plate=sel(lambda n:n=='BarPlates'); bar=sel(lambda n:n=='Barbell'); frame=sel(lambda n:n=='BenchFrame'); pad=sel(lambda n:n=='BenchPad'); eye=sel(lambda n:n.startswith('Eye'))
fg=idx>0; bgc=col[3,3]; vis=np.abs(col-bgc).sum(2)>14
PAL=dict(bg='#f4efe6',ink='#120d0e',skin='#dcb193',half='#a46f5b',shadow='#643a38',blk='#141117',hi='#fbe6d0',hair='#0c0c10',hair2='#1d2029',hair3='#3a4152',sh='#17181e',sh2='#22242d',plate='#3f434d',plate2='#545966',plateD='#2e313a',pad='#3b3f49',padL='#565b68',padD='#2b2e37',fr='#8d929d',frL='#b3b7c0',frD='#686d78',st='#c3c8d2',stL='#f2f4f7',stD='#7d8391',
 m='#c5262b',mL='#e2443f',mD='#8f161d',mDD='#560c13',t='#dfe3ea',tL='#f7f8fa',tD='#aab3c2',tDD='#737d8f',eye='#ffffff')
import os
GOLD=bool(os.environ.get('GOLD'))
if GOLD: PAL.update(skin='#e9b028',half='#b8780f',shadow='#6a3d08',hi='#fff0a0',glow='#f9d661',ink='#100a06',blk='#100a06')
rgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S); c.set_source_rgb(*rgb(PAL['bg'])); c.paint(); c.set_fill_rule(1)
def resamp(q,st,closed):
    if closed: q=np.r_[q,q[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(8,int(d[-1]/st)); u=np.linspace(0,d[-1],n,endpoint=not closed); return np.stack([np.interp(u,d,q[:,k]) for k in(0,1)],1)
def smooth(q,s,st=2.):                                        # closed curve, sigma in px; sharp corners survive because sigma is small
    n=len(q); k=min(int(3*s/st),n//2-1)
    if k<1: return q
    x=np.arange(-k,k+1)*st; w=np.exp(-x*x/2/s/s); w/=w.sum(); p=np.r_[q[-k:],q,q[:k]]; return np.stack([np.convolve(p[:,i],w,'valid') for i in(0,1)],1)
def cont(m,pre,sig,amin=400,eps=0):
    f=np.pad(g(m,pre),2); o=[]
    for q in find_contours(f,.5):
        q=q[:,::-1][:-1]-2; a=.5*abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))
        if a<amin or len(q)<9: continue
        q=resamp(q,2.,True)
        if eps: q=resamp(cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),eps,True)[:,0].astype(float),2.,True)
        o.append(smooth(q,sig) if sig else q)
    return o
def calm(Q,zones):                                              # extra smoothing of the outline only where the old one wobbled
    o=[]
    for q in Q:
        w=np.zeros(len(q)); big=smooth(q,17)
        for x0,y0,x1,y1 in zones: w=np.maximum(w,((q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)).astype(float))
        k=np.ones(31)/31; w=np.convolve(np.r_[w[-15:],w,w[:15]],k,'valid'); o.append(q*(1-w[:,None])+big*w[:,None])
    return o
def path(Q):
    for q in Q: c.move_to(*(q[0]+.5)); [c.line_to(*(p+.5)) for p in q[1:]]; c.close_path()
def fill(Q,k): path(Q); c.set_source_rgb(*rgb(PAL[k])); c.fill()
def edge(Q,w,k='ink',join=1): path(Q); c.set_source_rgb(*rgb(PAL[k])); c.set_line_width(w); c.set_line_join(join); c.stroke()
def clip(Q): c.save(); path(Q); c.clip()
def cr(P,n=24):                                               # smooth curve through hand-placed points (centripetal Catmull-Rom)
    P=np.array(P,float); P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1:i+3]; t=[0]; [t.append(t[-1]+max(np.linalg.norm(b-a),1e-3)**.5) for a,b in((p0,p1),(p1,p2),(p2,p3))]; T=np.linspace(t[1],t[2],n,endpoint=False)[:,None]
        A1=(t[1]-T)/(t[1]-t[0])*p0+(T-t[0])/(t[1]-t[0])*p1; A2=(t[2]-T)/(t[2]-t[1])*p1+(T-t[1])/(t[2]-t[1])*p2; A3=(t[3]-T)/(t[3]-t[2])*p2+(T-t[2])/(t[3]-t[2])*p3
        B1=(t[2]-T)/(t[2]-t[0])*A1+(T-t[0])/(t[2]-t[0])*A2; B2=(t[3]-T)/(t[3]-t[1])*A2+(T-t[1])/(t[3]-t[1])*A3; o.append((t[2]-T)/(t[2]-t[1])*B1+(T-t[1])/(t[2]-t[1])*B2)
    return np.r_[np.concatenate(o),P[-2:-1]]
def ink(P,w,a=.25,b=.25,k='ink'):                             # one deliberate stroke; a,b = how much of each end tapers (0 = joins another line)
    q=cr(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,d[-1],max(12,int(d[-1]/3))); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)+.5; t=u/d[-1]
    f=lambda x:.12+.88*np.sin(np.clip(x,0,1)*np.pi/2); ww=w*(f(t/a) if a else 1)*(f((1-t)/b) if b else 1)*np.ones(len(t)); T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; M=np.stack([-T[:,1],T[:,0]],1)*ww[:,None]/2
    L=np.r_[q+M,(q-M)[::-1]]; c.set_source_rgb(*rgb(PAL[k])); c.set_fill_rule(0); c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.close_path(); c.fill()
    for e,r,z in((q[0],ww[0],a),(q[-1],ww[-1],b)):
        if not z: c.arc(e[0],e[1],r/2,0,7); c.fill()
    c.set_fill_rule(1)
OUT,MED,INN=11.,8.,5.6
resample_poly=lambda q:cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),4.,True)[:,0].astype(float)
def tips(v,wmax=26,ext=7):                                    # a blunt lock end (two close corners) becomes one sharp point
    v=v.copy(); cx=np.sign(np.dot(v[:,0],np.roll(v[:,1],-1))-np.dot(v[:,1],np.roll(v[:,0],-1))); i=0
    while i<len(v)-1 and len(v)>8:
        n=len(v); a,b,p,q=v[i],v[i+1],v[i-1],v[(i+2)%n]; w=np.linalg.norm(b-a); d1,d2=a-p,b-q; l1,l2=np.linalg.norm(d1),np.linalg.norm(d2)
        if w<wmax and min(l1,l2)>w*.8:
            d1/=l1; d2/=l2; e=b-a
            if d1@d2>.3 and (d1[0]*e[1]-d1[1]*e[0])*cx>0 and (e[0]*-d2[1]+e[1]*d2[0])*cx>0: m=d1+d2; v[i]=(a+b)/2+m/np.linalg.norm(m)*(w*.7+ext); v=np.delete(v,i+1,0); continue
        i+=1
    return v
HALF=[[(1690,980),(1960,1000),(1996,1080),(1985,1130),(1950,1190),(1906,1150),(1840,1250),(1690,1120)],
 [(1900,1150),(1985,1120),(2006,1040),(2018,1130),(2030,1222),(2010,1240),(1920,1262)],[(2003,830),(2036,850),(2046,935),(2088,985),(2062,1026),(2030,1014),(2008,930)],
 [(2392,1132),(2430,1150),(2560,1290),(2506,1284),(2446,1214)],[(2500,1340),(2521,1388),(2506,1442),(2474,1504),(2432,1563),(2345,1620),(2223,1588),(2229,1536),(2318,1506),(2402,1452),(2456,1392)],
 [(2196,1474),(2218,1508),(2230,1542),(2223,1590),(2182,1622),(2144,1704),(2112,1738),(2084,1756),(2122,1662),(2172,1580),(2190,1520)],
 [(2345,1620),(2326,1664),(2256,1798),(2232,1850),(2120,1990),(2182,1860),(2184,1790),(2216,1692),(2230,1610)],
 [(1990,1466),(1988,1508),(2002,1546),(1968,1634),(1935,1540),(1920,1440),(1948,1500)],[(1904,1486),(1928,1510),(1970,1630),(1860,1760),(1780,1760),(1800,1704),(1862,1610)],
 [(2514,1420),(2580,1470),(2634,1420),(2662,1470),(2684,1590),(2722,1740),(2742,1892),(2726,1902),(2664,1856),(2650,1782),(2584,1716),(2538,1650),(2478,1578),(2430,1563),(2474,1504)],
 [(2584,1716),(2552,1722),(2522,1750),(2486,1762),(2456,1744),(2416,1750),(2388,1730),(2372,1692),(2430,1712),(2500,1690),(2548,1640),(2566,1676)],
 [(2332,1660),(2368,1688),(2388,1730),(2416,1750),(2456,1744),(2486,1762),(2522,1750),(2552,1722),(2584,1716),(2620,1738),(2650,1782),(2663,1830),(2664,1858),(2640,1912),(2570,1900),(2456,1884),(2366,1879),(2220,1850),(2256,1798)],
 [(2320,1868),(2456,1884),(2516,1938),(2534,1978),(2580,1920),(2640,1912),(2606,2080),(2480,2060),(2360,1990)],
 [(1360,1772),(1440,1780),(1600,1880),(1280,1880),(1338,1836)],[(1212,1590),(1300,1600),(1330,1572),(1350,1600),(1320,1640),(1210,1622)]]
SHAD=[[(1998,1066),(1985,1130),(1950,1190),(1912,1172),(1840,1250),(1800,1196),(1862,1186),(1932,1116)],[(1896,1160),(1968,1134),(1990,1196),(1960,1236),(1920,1252)],
 [(2521,1396),(2506,1442),(2474,1504),(2432,1563),(2388,1598),(2345,1620),(2282,1606),(2374,1552),(2446,1478),(2500,1400)],[(2345,1620),(2326,1664),(2256,1798),(2228,1852),(2196,1896),(2226,1786),(2290,1660)],
 [(1948,1580),(1974,1634),(1860,1764),(1806,1764),(1896,1662)],[(2430,1563),(2500,1520),(2594,1548),(2650,1640),(2688,1750),(2712,1892),(2664,1856),(2650,1782),(2584,1716),(2538,1650),(2478,1578)],
 [(2332,1660),(2368,1688),(2384,1722),(2352,1762),(2372,1846),(2222,1840),(2256,1798)],[(2664,1858),(2640,1912),(2500,1886),(2572,1838),(2655,1808)]]
lum=col.mean(2); grow=lambda m,r:cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(2,(2*r+1,)*2))>0
def tone(m,test,pre,sig,amin,eps=0):                          # a flat plane inside region m
    w=g(m,pre); f=g(m&test,pre)/np.maximum(w,1e-3); return cont(np.where(grow(m,8),f,0)>.5,2.,sig,amin,eps)
skin=fg&~hair&~shorts&~plate&~bar&~frame&~pad; skin|=eye
# ---- the old painted shading, laid under the new lines
OLD=cv2.imread('/tmp/dg_steel.png'); keep=[]
def paint(Q,m,src=None):
    src=OLD if src is None else src; e=cv2.erode(m.astype(np.uint8),np.ones((7,7),np.uint8)); e=e if e.any() else m.astype(np.uint8); ys,xs=np.where(grow(m,16)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    E=e[y0:y1,x0:x1]; _,L=cv2.distanceTransformWithLabels(1-E,2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.where(E>0); lut=np.zeros(L.max()+1,np.int64); lut[L[iy,ix]]=np.arange(len(iy)); k=lut[L]; im=src[y0:y1,x0:x1][iy[k],ix[k]]
    b=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]); st=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_RGB24,b.shape[1]); buf=bytearray(b.tobytes()); keep.append(buf); sf=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_RGB24,b.shape[1],b.shape[0],st); clip(Q); c.set_source_surface(sf,int(x0),int(y0)); c.paint(); c.restore()
# ---- props
def prop(m,base,tones,w=OUT*.85,sig=1.2,amin=700):
    Q=cont(m,1.2,sig,300,0 if sig>5 else 1.2); fill(Q,base); clip(Q)
    c.restore(); paint(Q,m); edge(Q,w); return Q
holes=lambda m,a:m|np.isin((L_:=cv2.connectedComponentsWithStats((~m).astype(np.uint8)))[1],[i for i in range(1,L_[0]) if L_[2][i,4]<a])
prop(frame,'fr',[(lum>158,'frL'),(lum<120,'frD')]); prop(pad,'pad',[(lum>47,'padL'),(lum<33,'padD')])
SQ=cont(holes(shorts,4000),3,13,3000,0); fill(SQ,'sh'); clip(SQ); c.restore(); paint(SQ,shorts)
# ---- skin
sk2=holes(cv2.morphologyEx(skin.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0,900)
SK=calm(cont(sk2,2.5,7,500),[(2060,930,2850,1890),(1700,1190,1960,1420),(1330,1580,1800,1800),(1520,1815,1965,1905),(1940,1650,2010,1800),(2200,1900,2900,2120)]); 
if GOLD:                                                      # line weight: the outline swells on the shadow side (down and away from the light)
    for k in(3,6): c.save(); c.translate(k*.75,k); edge(SK,OUT); c.restore()
fill(SK,'skin'); clip(SK); R=col[...,0]
mid=(R<206); deep=(R<150)
c.restore(); clip(SK)
# ---- mixed shading: the old tones and the redrawn planes as light levels (0 deep .. 4 rim), averaged, then cut into crisp shapes again
from planes44 import HALF,LIT,CORE,BLACK,HIGH,GLOW; soft=lambda P:smooth(resamp(np.array(P,float),2.,True),2.2); WO=float(os.environ.get('WO','.48'))
def ras(P,L,v): cv2.fillPoly(L,[np.round(soft(P)*16).astype(np.int32)],v,cv2.LINE_8,4)
NL=np.full((H,W),2.,np.float32)
for G_,v in((GLOW,3.),(HALF,1.),(LIT,2.),(CORE,0.),(HIGH,4.)):
    for P in G_: ras(P,NL,v)
skr=np.zeros((H,W),np.uint8); [cv2.fillPoly(skr,[np.round(q).astype(np.int32)],1) for q in SK]; rim=(skr>0)&~(cv2.warpAffine(skr,np.float32([[1,0,-17],[0,1,15]]),(W,H))>0)&grow(~fg,34); Y_,X_=np.mgrid[0:H,0:W]; rim&=(X_>2060)&(X_<2790)&(Y_>880)&(Y_<1880)
e=cv2.erode((skin&~eye).astype(np.uint8),np.ones((7,7),np.uint8)); _,lb=cv2.distanceTransformWithLabels(1-e,2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.where(e>0); lut=np.zeros(lb.max()+1,np.int64); lut[lb[iy,ix]]=np.arange(len(iy)); OLm=lum[iy,ix][lut[lb]]
OL=np.interp(OLm,[68,106,146,185,215],[0,1,2,3,3.7]).astype(np.float32)
u8=np.clip(OL*50,0,255).astype(np.uint8); u8=cv2.medianBlur(u8,31); OL=g(u8,3)/50                                            # drops the little specks, keeps the shapes
legs=Y_>2150; MX=np.where(legs,OL,WO*OL+(1-WO)*g(NL,2.)); reg_=grow(skr>0,6)
fill(SK,'shadow')
for t,k in((.42,'#8c560b'),(.95,'#b5770f'),(1.42,'#d0961c'),(1.80,'#e9b028'),(2.42,'#f3c843'),(2.95,'#fbdc6c')):
    PAL['x']=k; m_=holes((MX>t)&reg_,1500); fill(cont(m_,3.2,3.,1100,1.6),'x')
PAL['x']='#b5770f'; fill([soft([(1866,1184),(1902,1174),(1932,1156),(1962,1122),(1986,1078),(1998,1030),(1962,1034),(1920,1090),(1872,1130)])],'x'); fill([soft(CORE[1])],'shadow')   # jaw stays lit above the edge, the neck goes dark below it
fill(cont(rim,2.5,4,900,3.5),'hi')
for P in HIGH: fill([soft(P)],'hi')
for P in BLACK: fill([soft(P)],'blk')
c.restore()
# ---- forearm cutaway: original muscle render, flattened to clean tones, kept inside the arm outline
def along(f,m,n=22,it=2):                                      # average along the fibre direction: long clean strands, crisp across
    ys,xs=np.where(grow(m,30)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; f=f.astype(np.float32); F=f[y0:y1,x0:x1].copy(); L=cv2.GaussianBlur(red[y0:y1,x0:x1].mean(2),(0,0),1.5); gx,gy=cv2.Sobel(L,5,1,0),cv2.Sobel(L,5,0,1); b=lambda q:cv2.GaussianBlur(q,(0,0),13)
    th=.5*np.arctan2(2*b(gx*gy),b(gx*gx)-b(gy*gy))+np.pi/2; vx,vy=np.cos(th).astype(np.float32),np.sin(th).astype(np.float32); s_=np.where(vx<0,-1,1); vx*=s_; vy*=s_; Y,X=np.mgrid[0:F.shape[0],0:F.shape[1]].astype(np.float32)
    for _ in range(it):
        A=F.copy(); k=1
        for sg in(1,-1):
            px,py=X.copy(),Y.copy()
            for i in range(n): dx,dy=cv2.remap(vx,px,py,1),cv2.remap(vy,px,py,1); px+=sg*dx*1.6; py+=sg*dy*1.6; A+=cv2.remap(F,px,py,1,borderMode=cv2.BORDER_REPLICATE); k+=1
        F=A/k
    f=f.copy(); f[y0:y1,x0:x1]=F; return f
def cutaway(win,tx,t1,t0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(cr(win+[win[0]],16)).astype(np.int32)],1); m=(m>0)&(cv2.distanceTransform(sk2.astype(np.uint8),2,5)>8); m=cv2.morphologyEx(np.pad(m.astype(np.uint8),60),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)))[60:-60,60:-60]>0; m&=grow(~(~sk2),0)
    Q=cont(m,2.,5,1500); yy,xx=np.mgrid[0:H,0:W]; bad=(((red[...,0]-red[...,2]>60)&(red[...,1]-red[...,2]>40))|(red.mean(2)<34))&(xx>1940)&(xx<2135)&(yy<1850); r_=cv2.imread(B+'dr_E.png').astype(np.float32); k_=np.clip((r_[...,2]-r_[...,1]-40)/50,0,1)[...,None]; r_=np.clip(r_*(1+.18*k_),0,255).astype(np.uint8); paint(Q,m&~grow(bad,4),r_); c.save()
    c.restore(); edge(Q,INN); return m
near=[(2182,1790),(2130,1802),(2060,1801),(2010,1812),(1975,1812),(1945,1830),(1905,1862),(1850,1857),(1760,1848),(1680,1850),(1610,1868),(1570,1880),(1540,1960),(1620,1990),(1760,2004),(1960,2000),(2080,1970),(2150,1920),(2180,1860)]
far=[(1742,1618),(1722,1640),(1690,1662),(1640,1660),(1560,1640),(1470,1634),(1400,1634),(1335,1620),(1345,1640),(1410,1688),(1500,1712),(1600,1734),(1720,1744),(1785,1738),(1796,1705),(1770,1665),(1752,1625)]
WM=cutaway(near,1790,1730,1640)|cutaway(far,1570,1530,1440)
# ---- bar and plates (in front of the far things, behind the hands as in the original ids)
prop(plate,'plate',[(lum>38,'plate2')],sig=14); prop(bar,'st',[(lum>215,'stL'),(lum<140,'stD')],MED)
# ---- interior muscle lines, placed by hand on the original landmarks
clip(SK)
for P,w,a,b in[
 ([(2026,1112),(2024,1170),(2036,1222),(2064,1268),(2105,1312)],INN,.35,0),                                               # neck into collarbone
 ([(2105,1312),(2108,1284),(2128,1262),(2168,1238),(2212,1212),(2262,1200),(2330,1202),(2392,1207),(2428,1221),(2452,1248)],MED,0,.35),   # top of the shoulder
 ([(2105,1312),(2120,1352),(2140,1398),(2160,1436),(2196,1474),(2218,1508),(2228,1542),(2223,1588)],MED,0,0),              # shoulder over biceps
 ([(2223,1588),(2230,1640),(2216,1692),(2194,1738),(2182,1790)],INN,0,0),                                                 # biceps / triceps
 ([(2223,1588),(2282,1606),(2345,1620)],MED,0,0),([(2508,1332),(2521,1388),(2506,1442),(2472,1504),(2430,1563),(2388,1598),(2345,1620)],MED,.3,0), # rear shoulder
 ([(2345,1620),(2326,1664),(2290,1730),(2256,1798),(2228,1846)],MED,0,0),                                                 # triceps over the ribs
 ([(2116,1416),(2062,1463),(2022,1516),(1994,1566),(1974,1612),(1964,1642)],MED,.3,0),                                     # biceps over the chest
 ([(2220,1595),(2186,1621),(2162,1663),(2144,1704),(2112,1738),(2076,1768),(2040,1803)],INN,0,.2),
 ([(1927,1380),(1918,1430),(1922,1482),(1935,1540),(1950,1590),(1968,1628)],MED,.25,0),                                    # chest over the far arm
 ([(2080,1322),(2034,1334),(2008,1358),(2000,1414),(1989,1466),(1988,1508),(2002,1546)],INN,.25,0),                        # chest fold
 ([(2430,1563),(2478,1578),(2510,1612),(2538,1650),(2566,1676),(2584,1716)],INN,0,0),([(2332,1660),(2368,1688),(2388,1730),(2416,1750),(2456,1744)],INN,0,0),([(2456,1744),(2486,1762),(2522,1750),(2552,1722),(2584,1716)],INN,0,0),
 ([(2584,1716),(2620,1738),(2650,1782),(2663,1830),(2664,1858),(2654,1892),(2634,1924)],INN,0,.35),([(2664,1856),(2698,1884),(2726,1902),(2752,1894),(2778,1880)],INN,0,.3),
 ([(2366,1879),(2412,1887),(2456,1884),(2492,1910),(2516,1938),(2534,1978)],INN,.3,.35),([(1906,1510),(1882,1543),(1850,1574)],INN,.4,.4),
 ([(2003,858),(2007,914),(1998,950),(1976,973),(1956,990)],INN,0,.2),([(1978,892),(1962,904),(1960,924)],INN*.8,.4,.4)]: ink(P,w,a,b)
c.restore()
edge(SK,OUT); edge(SQ,OUT*.9); clip(SQ); BQ=cont(holes(band,3000),3,13,4000); edge(BQ,INN); c.restore()
# ---- eye
E=np.array([(1819,1025),(1847,1048),(1829,1078),(1819,1102),(1811,1100),(1813,1052)],float); cx,cy=E.mean(0); rg=cairo.RadialGradient(cx,cy,8,cx,cy,50); rg.add_color_stop_rgba(0,1,1,1,.6); rg.add_color_stop_rgba(1,1,1,1,0); clip(SK); c.arc(cx,cy,50,0,7); c.set_source(rg); c.fill(); c.restore(); clip(SK); fill([E],'eye'); c.restore()
# ---- hair: original locks, flattened to three tones, tips kept sharp
hm=cv2.morphologyEx(hair.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0; hm=holes(cv2.morphologyEx(hm.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)))>0,2600); HQ=[tips(resample_poly(q)) for q in cont(hm,1.0,0,1500,0)]; paint(HQ,hair); clip(HQ); c.push_group(); fill(tone(hair,lum>31,2.5,2.0,500,1.5),'hair3'); c.pop_group_to_source(); c.paint_with_alpha(.6); c.restore(); edge(HQ,MED,'ink',0)
import os
fill([np.array([(1818,1022),(1849,1047),(1831,1077),(1820,1106),(1811,1099),(1812,1052)],float)],'eye')   # crisp eye on top of the fringe
if os.environ.get('MARKS'):                                    # the strain marks of the old thumbnail: shake arcs and the vein mark, same places
    hands=sel(lambda n:n.startswith('HandMerged')).astype(np.uint8); n_,_,st,cen=cv2.connectedComponentsWithStats(hands); c.set_line_cap(1)
    for i in range(1,n_):
        if st[i,4]<3000: continue
        for k in range(3):
            r=max(st[i,2],st[i,3])*.62+k*38; c.new_sub_path(); c.arc(cen[i][0],cen[i][1],r,np.pi-.32+k*.05,np.pi+.32-k*.05); c.set_source_rgb(0,0,0); c.set_line_width(22-k*4); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(11-k*2.5); c.stroke()
    R=58; c.save(); c.translate(2005,880); c.rotate(.3)
    for wd,cl in((.42,(.07,.02,.02)),(.24,(.85,.12,.10))):
        for q in range(4): c.save(); c.rotate(q*np.pi/2); c.move_to(R*.18,R*.9); c.curve_to(R*.18,R*.35,R*.35,R*.18,R*.9,R*.18); c.restore()
        c.set_source_rgb(*cl); c.set_line_width(R*wd); c.stroke()
    c.restore()
S.flush(); im=np.frombuffer(bytes(S.get_data()),np.uint8).reshape(H,W,4)[...,:3].copy(); cv2.imwrite(sys.argv[1],im)
ref=cv2.imread(B+'d_cut.png').astype(int); ref=np.abs(ref-ref[3,3]).sum(2)>30
al=fg.astype(np.uint8)*255; q=np.abs(im.astype(int)-im[3,3].astype(int)).sum(2)>30; fil=lambda m:holes(m,10**5); a_,b_=fil(q),fil(ref); print('silhouette overlap with the original drawing: %.4f'%((a_&b_).sum()/(a_|b_).sum())); cv2.imwrite('/tmp/diff.png',np.dstack([(a_&b_)*90,(a_&~b_)*255,(b_&~a_)*255]).astype(np.uint8)[500:2150,900:2900])
A=np.full((H,W,3),(230,239,244),np.uint8); solid=holes(q|(cv2.erode(fg.astype(np.uint8),np.ones((9,9),np.uint8))>0),9000); n_,l_,st_,_=cv2.connectedComponentsWithStats((~fg).astype(np.uint8)); e_=set(np.r_[l_[0],l_[-1],l_[:,0],l_[:,-1]].tolist()); solid&=~(np.isin(l_,[i for i in range(1,n_) if i not in e_ and st_[i,4]>1500 and not fg[l_==i].any()])&~q); A[cv2.erode(solid.astype(np.uint8),np.ones((5,5),np.uint8))>0]=0; cv2.imwrite(sys.argv[2],A)
