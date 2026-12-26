# hand-drawn fist for the punch shot. python3 fist_paint.py in_s.png base out_s.png     coordinates below are in a 1.6x view of the box (110,180)-(640,640) of the shot
import cv2,sys,json,numpy as np
from scipy.interpolate import CubicSpline
fi,base,fo=sys.argv[1:4]; S=cv2.imread(fi).astype(np.float32); K=4; x0,y0,x1,y1=110,180,760,720; q=K/1.6; W,H=(x1-x0)*K,(y1-y0)*K; hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s*q)
src=cv2.resize(S[y0:y1,x0:x1],(W,H),interpolation=cv2.INTER_CUBIC); fg=cv2.resize((cv2.imread(base+'_id.png')[y0:y1,x0:x1].sum(2)>8).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); fg=g(fg,2)>.5; Y,X=np.mgrid[0:H,0:W].astype(np.float32)/q
def curve(p,n=260,closed=False):
    p=np.array(p,float); p=np.vstack([p,p[:1]]) if closed else p; t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T)**.5)]; return CubicSpline(t,p,bc_type='periodic' if closed else 'natural')(np.linspace(0,t[-1],n))
def shape(p,soft=0,smooth=True): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((curve(p,closed=True) if smooth else np.array(p,float))*q).astype(np.int32)],1); return g(m,soft) if soft else m.astype(np.float32)
def dist(p): m=np.ones((H,W),np.uint8); cv2.polylines(m,[np.round(curve(p)*q).astype(np.int32)],False,0,1); return cv2.distanceTransform(m,2,5)/q
near=lambda p,r,s=3:1/(1+np.exp(np.clip((dist(p)-r)/s,-30,30)))
T=np.full((H,W),.40,np.float32)
def mix(m,v): global T; T=T*(1-m)+v*m
FOLD=[(207,132),(192,165),(183,205),(180,250),(184,300)]; TL=[(245,74),(243,118),(257,163),(264,206),(258,250)]; TR=[(410,152),(430,192),(474,268),(524,350),(548,392)]
idx=shape([(74,322),(44,265),(58,212),(108,148),(150,102),(196,76),(245,74),(243,118),(257,163),(264,206),(258,250),(236,286),(200,304),(160,330),(115,336)]); prox=shape([(74,322),(44,265),(58,212),(108,148),(150,102),(196,70),(228,74),(218,104),(207,132),(192,165),(183,205),(180,250),(184,300),(160,330),(115,336)])
thumb=shape([(245,74),(275,46),(310,40),(352,44),(390,55),(425,78),(450,105),(448,146),(410,152),(430,192),(474,268),(524,350),(552,400),(565,440),(530,480),(470,470),(410,425),(350,365),(300,305),(258,250),(264,206),(257,163),(243,118)])
fing=shape([(410,152),(440,140),(500,165),(560,225),(595,300),(580,370),(548,392),(524,350),(474,268),(430,192)])
fade=1/(1+np.exp(np.clip((X*.62+Y*.78-585)/16,-30,30))); thumb=thumb*fade
# back of the hand: shade, the pad between thumb and index catches light
mix(shape([(92,344),(150,342),(215,330),(275,350),(335,405),(372,452),(330,446),(255,412),(175,384),(118,366)],5),.66); mix(near([(60,330),(150,392),(280,452),(380,520),(470,575)],24,7),.24)
# index: outer half lit, inner half tucked in shade
mix(prox,.97); mix(prox*near(FOLD[1:],15,2.2),.62); mix(prox*shape([(60,300),(100,300),(150,312),(200,306),(190,345),(110,350),(66,336)],5),.72)
mid=np.clip(idx-prox,0,1); mix(mid,.93); mix(mid*shape([(176,196),(270,186),(275,310),(170,315)],7,False),.74); mix(mid*near(TL,17,2.2),.40); mix(mid*near([(184,304),(222,292),(260,256)],12,4),.36)
# thumb: lit along the top and the near side, one crisp edge into shade
mix(thumb,.55); mix(thumb*shape([(236,70),(275,36),(330,34),(368,50),(356,92),(352,140),(372,196),(402,250),(436,322),(455,382),(425,372),(378,318),(330,282),(292,262),(262,236),(268,206),(258,163),(240,118)],2.2),.95); mix(thumb*shape([(300,120),(335,112),(342,150),(352,196),(330,206),(306,172)],10),.84); mix(thumb*shape([(395,300),(440,345),(490,415),(505,450),(470,440),(420,385)],12),.70); mix(thumb*near(TR,13,4),.40)
mix(thumb*shape([(372,108),(410,112),(452,104),(455,150),(410,154),(385,146),(366,128)],3),.36)      # under the tip
# three fingers behind the thumb
L1=[(438,142),(462,180),(480,228),(482,276)]; L2=[(500,186),(530,238),(545,292),(526,344)]
mix(fing,.56); mix(shape([(448,152),(478,160),(500,186),(512,212),(498,226),(476,196)],3)*fing,.90); mix(shape([(516,214),(540,226),(562,256),(566,290),(552,284),(540,246)],3)*fing,.86); mix(fing*near(L1,11,3),.32); mix(fing*near(L2,10,3),.32); mix(fing*near(TR,20,3),.17); mix(fing*near([(596,300),(590,350),(560,385)],16,4),.26)
R=[(0,'#2f110f'),(.14,'#5a2a24'),(.26,'#854a3c'),(.42,'#ad6c55'),(.58,'#cd8e70'),(.74,'#e8b08d'),(.90,'#f5c8a5'),(1,'#f9d4b4')]; col=np.stack([np.interp(T,[a for a,_ in R],[hx(c)[j] for _,c in R]) for j in range(3)],-1).astype(np.float32)
nail=[(352,60),(376,58),(404,68),(426,88),(424,101),(402,98),(374,88),(354,78)]; nm=shape(nail,.6)[...,None]; nc=hx('#f7cdb8')*(1-np.clip((Y-62)/45,0,1)[...,None]*.35)+hx('#d9907c')*np.clip((Y-62)/45,0,1)[...,None]*.35; col=col*(1-nm)+nc*nm; cu=shape([(358,63),(376,62),(398,71),(400,76),(376,70),(360,70)],1.2)[...,None]; col=col*(1-cu*.7)+hx('#ffe9dc')*cu*.7
ink=np.zeros((H*2,W*2),np.uint8)
def line(p,w,a=.12,b=.02,peak=.5,n=700):                          # brush stroke: thin where it starts and ends, fat at the peak
    c=curve(p,n)*q*2; t=np.linspace(0,1,n); f=np.where(t<peak,a+(1-a)*np.sin(np.pi/2*t/peak),b+(1-b)*np.cos(np.pi/2*(t-peak)/(1-peak)))
    for (x,y),r in zip(c,f*w*q): cv2.circle(ink,(int(x*8),int(y*8)),max(1,int(r*8)),255,-1,cv2.LINE_AA,3)
line(FOLD,8.0,.04,.75,.85); line([(182,300),(206,297),(234,280),(259,250)],6.5,.8,.6,.4); line(TL,7.5,.75,.6,.35); line([(258,248),(276,276),(304,310),(334,356)],5.5,1.,.02,.02)
line(TR,7.5,.5,.12,.35); line([(446,140),(424,150),(408,153)],6,.6,.8,.5); line(L1,6.5,.8,.1,.35); line(L2,6.5,.8,.1,.35)
line(nail+nail[:1],2.0,.7,.7,.4)
for p,w in(([(196,196),(214,190),(236,192)],2.2),([(194,207),(213,201),(238,203)],2.6),([(263,132),(286,113),(318,104)],2.8),([(270,146),(292,128),(320,120)],2.2),([(342,236),(366,222),(394,216)],2.6),([(350,248),(372,235),(394,230)],2.0),([(142,116),(158,122),(170,136)],2.8),([(130,130),(146,136),(156,149)],2.2),([(474,172),(486,170),(496,177)],2.),([(540,240),(551,240),(558,248)],2.),([(84,282),(96,296),(116,304)],2.4),([(404,120),(420,124),(436,121)],1.8)): line(p,w,.05,.03,.45)
ink=cv2.resize(ink,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.; col=col*(1-ink)+hx('#120808')*ink
# keep the drawn outline, melt into the wrist
lum=src@np.array([.114,.587,.299],np.float32); di=cv2.distanceTransform(fg.astype(np.uint8),2,5)/q; keep=np.clip((di-5.5)/1.6,0,1); wr=np.clip(((590-X)*.62+(415-Y)*.0+(430-Y)*.55+18)/60,0,1); w=(keep*wr)[...,None]
o=src*(1-w)+col*w; cx,cy=(846,676) if base.endswith('ts') else (822,662); e=np.hypot((X-cx)*.85+(Y-cy)*.52,((Y-cy)*.85-(X-cx)*.52)*1.25); bl=(1/(1+np.exp(np.clip((e-66)/5,-30,30))))[...,None]*np.clip((di-9)/4,0,1)[...,None]; ring=(e>66)&(e<90)&(lum>190)&fg      # lone dark spot on the wrist: gone
if ring.sum()>50: o=o*(1-bl)+np.maximum(o,np.median(src[ring],0))*bl
o=cv2.resize(o,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); S[y0:y1,x0:x1]=o; cv2.imwrite(fo,np.clip(S,0,255).astype(np.uint8))
