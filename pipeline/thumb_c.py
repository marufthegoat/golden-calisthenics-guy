# chained-forearm punch, new angle. Everything works at double size, then shrinks.  python3 thumb_c.py out.png
#   rig/pn_full_s.png = whole body drawn, rig/pn_* = same without forearm skin, rig/d3_* = 3D muscle, chain, lock
import cv2,json,os,sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
E=os.environ.get; CX,CY,CW=[float(v) for v in E('CROP','322,243,1300').split(',')]; CH=CW*9/16; x0,y0,w0,h0=[int(round(v*2)) for v in(CX,CY,CW,CH)]; hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32); g=lambda a,s:cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),s)
def cut(p,fl=-1):
    i=cv2.imread(p,fl); o=np.zeros((h0,w0)+i.shape[2:],i.dtype); o[:]=i[3,3]; sx,sy=max(x0,0),max(y0,0); q=i[sy:y0+h0,sx:x0+w0]; o[sy-y0:sy-y0+q.shape[0],sx-x0:sx-x0+q.shape[1]]=q; return o
FULL,CUTI=cut('rig/pn_full_s.png').astype(np.float32),cut('rig/pn_s.png').astype(np.float32); ids=json.load(open('rig/pn_ids.json')); q=cut('rig/pn_id.png',1)[...,::-1].astype(int)//8; idx=q[...,0]|(q[...,1]<<5)|(q[...,2]<<10); INK='#120907'; BG=hx(E('BG','#a9d0f7')); bg0=np.array([232,227,219],np.float32)
def alpha(I):                                                                   # soft cut-out along the outline
    d=np.abs(I-bg0).max(2); n,l,st,_=cv2.connectedComponentsWithStats((d<4).astype(np.uint8),connectivity=4); bg=np.isin(l,[i for i in range(1,n) if st[i,4]>1200]); near=cv2.dilate(bg.astype(np.uint8),np.ones((7,7)))>0; a=np.where(near,np.clip((bg0.mean()-I.mean(2))/(bg0.mean()-22),0,1),1.).astype(np.float32); a[bg]=0; return a
aC,aF=alpha(CUTI),alpha(FULL); inner=np.clip((cv2.distanceTransform((aC>.5).astype(np.uint8),2,5)-13)/3,0,1)[...,None]; col=CUTI*(1-inner)+FULL*inner; hr0=np.isin(idx,[i+1 for i,k in enumerate(ids) if k.startswith(('Hair','Eye'))]); col[(aC<.98)&(aC>0)&~hr0]=hx(INK); print('hair kept',int(hr0.sum()),'hair mean',FULL[hr0].mean(0).round(),col[hr0].mean(0).round()); al=aC.copy(); fg=al>.02
shy0,shx0=np.mgrid[:col.shape[0],:col.shape[1]].astype(np.float32); shx0=shx0/2+CX; shy0=shy0/2+CY
# ---- skin: four clean tones
hr=np.isin(idx,[i+1 for i,k in enumerate(ids) if k.startswith(('Hair','Eye','Shorts','Waist'))]); L0=col.mean(2); warm=(col[...,2]-col[...,0])>14; SK=fg&~hr&(warm|(L0<80)); ink0=np.clip((66-L0)/30,0,1)*np.clip((g(np.maximum(L0,0),15)-L0-16)/14,0,1); hz=np.clip(1.6-1.6*np.hypot((shx0+458)/40,(shy0-455)/42),0,1); spk=np.clip(3-3*np.hypot((shx0-1253)/16,(shy0-590)/14),0,1); ink0=ink0*(1-spk)*(1-np.clip(hz*3,0,1))*(1-np.clip(3-3*np.hypot((shx0-1217)/16,(shy0-1008)/22),0,1)); ok=(SK&(L0>66)&warm).astype(np.float32); fb=lambda sg:g(L0*ok,sg)/np.maximum(g(ok,sg),1e-3)
H_,W_=L0.shape; yy,xx=np.mgrid[:H_,:W_].astype(np.float32); shotx=xx/2+CX; shoty=yy/2+CY
hand=np.clip((660-shotx)/50,0,1); face=np.clip(1.6-np.hypot((shotx-1260)/85,(shoty-560)/85),0,1); tor=np.clip(1-hand-face,0,1); Ls=np.where(g(ok,5)>.2,fb(float(E('SM','26')))*tor+fb(12.)*face*(1-hand)+fb(8.)*hand,fb(34))
for cx_,cy_,ra,rb,lo_ in eval(E('LIFT','[(1339,729,75,55,182),(1177,864,26,18,115)]')): z_=np.clip(2.2-2.2*np.hypot((shotx-cx_)/ra,(shoty-cy_)/rb),0,1); Ls=Ls*(1-z_)+np.maximum(Ls,lo_)*z_
J=json.load(open('rig/d3.json')); X0,Y0,X1,Y1=J['box']; rd=lambda n:cv2.imread('rig/d3_%s.png'%n,-1)[...,::-1].astype(np.float32)/65535
def place(a,fill=0.,X0=X0,Y0=Y0):                                                           # 3D passes into this crop
    o=np.full((H_,W_)+a.shape[2:],fill,np.float32); ox,oy=int(round((X0-CX)*2)),int(round((Y0-CY)*2)); ys,xs=max(oy,0),max(ox,0); q=a[ys-oy:ys-oy+H_-ys,xs-ox:xs-ox+W_-xs]; o[ys:ys+q.shape[0],xs:xs+q.shape[1]]=q; return o
idp=np.round(place(rd('id')[...,0])*200).astype(int); uvp,owp,nrp,lgt,zp=place(rd('uv')),place(rd('own')),place(rd('n'),.5),place(rd('l').mean(2)),place(rd('z')[...,0]); arm=idp==1; stl=idp>1; on=idp>0
drop=np.clip((.30-g(lgt,2.5))/.05,0,1)*np.clip((g(on,34)-.10)/.05,0,1)*(~on)*(lgt>0); Ls=Ls-drop*float(E('DROP','42'))                               # the muscle and the lock throw their shadow on him
HB=json.load(open('rig/hl.json')); fi=place(cv2.imread('rig/hl_f.png',-1)[...,2].astype(np.float32)/65535,0,HB[0],HB[1]); fz_=place(cv2.imread('rig/hl_z.png',-1)[...,2].astype(np.float32)/65535,0,HB[0],HB[1]); inh=(fi>0)&(shotx<HB[2]-60); fid=np.round((fi-.04)*8).astype(int)*inh; hd_in=inh&(cv2.distanceTransform(((al>.5)).astype(np.uint8),2,5)>11)      # fingers from the model
def jump(a,t): d=np.zeros(a.shape,bool); d[:,1:]|=np.abs(a[:,1:]-a[:,:-1])>t; d[1:]|=np.abs(a[1:]-a[:-1])>t; return d
fsm=g(fi,2.5); fr=np.round((fsm-.04)*8)*inh; ks=jump(fr,.5)&(fr>=2)&(np.roll(fr,1,1)>=2)&(np.roll(fr,1,0)>=2)&(shotx<548)&(shoty<440)&(fr<6); fe=(jump(fi,.05)|ks|jump(fz_,.0016))&inh&(cv2.erode(inh.astype(np.uint8),np.ones((9,9)))>0)&~((shotx>563)&(shotx<600)&(shoty>370)&(shoty<417)); n_,lb_,sa_,_=cv2.connectedComponentsWithStats(fe.astype(np.uint8),connectivity=8); fe=np.isin(lb_,[k for k in range(1,n_) if sa_[k,4]>40]); fd=cv2.distanceTransform((~fe).astype(np.uint8),2,5); fw=float(E('FLW','4.2')); fw=0
# final fist lines: smooth tapered strokes traced over the model's finger edges (x,y in picture pixels of the 322,243,1300 crop)
STK=[([(149,402),(137,367),(130,330),(132,312),(147,295),(175,280),(210,262),(240,256),(260,267),(264,285),(255,302),(232,325),(203,348)],.5,1),([(203,348),(224,374),(252,394),(290,401),(336,415)],1,.1),([(290,401),(306,386),(311,367)],1,.8),([(232,325),(265,342),(305,359),(330,365),(352,355),(363,335)],1,.9),([(291,205),(292,224),(283,248),(281,270),(295,293),(320,315),(345,330),(368,327),(387,312),(390,295),(380,280),(362,264),(347,245)],.3,.1),([(212,243),(215,262)],.3,.8)]
fk=np.zeros((H_*2,W_*2),np.uint8); from scipy.interpolate import splprep,splev
for p_,e0,e1 in STK:
    p_=(np.array(p_,float)*1300/1920+[322-CX,243-CY])*4; tck,_=splprep(p_.T,s=60,k=min(3,len(p_)-1)); u=np.linspace(0,1,900); X=np.array(splev(u,tck)).T; w_=np.minimum(np.minimum(e0+u/.22*(1-e0),1),np.minimum(e1+(1-u)/.22*(1-e1),1))*float(E('FLW','9.5'))
    for (a_,b_),r_ in zip(X,w_): cv2.circle(fk,(int(round(a_*16)),int(round(b_*16))),int(round(r_*16)),255,-1,cv2.LINE_AA,4)
fink=cv2.resize(fk,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255
wh=np.clip((HB[2]-110-shotx)/40,0,1); ink0=ink0*(1-wh*hd_in)+0; ink0=np.maximum(ink0,fink)
Lp=np.zeros_like(Ls)
for k in range(6): mk=((fid==k)&inh&ok.astype(bool)).astype(np.float32); Lp=Lp+(fid==k)*inh*g(L0*mk,float(E('FSM','7')))/np.maximum(g(mk,float(E('FSM','7'))),1e-3)
Ls=np.where(inh&(Lp>40),Ls*(1-wh)+Lp*wh,Ls)
TS=[(0,'#8d5039'),(float(E('T1','108')),'#b9785a'),(float(E('T2','144')),'#dda37e'),(float(E('T3','176')),'#f5cda8')]
def tidy(m,mn):
    m=m.astype(np.uint8)
    for v in(1,0):
        n,lb,sa,_=cv2.connectedComponentsWithStats(((m==v)&SK).astype(np.uint8),connectivity=4)
        for k in range(1,n):
            if sa[k,4]<mn: m[lb==k]=1-v
    return np.clip((g(m,5.5)-.5)/.16+.5,0,1)[...,None]
new=np.ones((H_,W_,3),np.float32)*hx(TS[0][1])
for t,k in TS[1:]: a=tidy(Ls>t,int(E('MINB','9000'))); new=new*(1-a)+hx(k)*a
ik=np.clip((g(np.where(SK,ink0,(L0<110)*1.),1.3)-.42)/.7+.5,0,1)[...,None]; w=SK[...,None].astype(np.float32); col=col*(1-w)+(new*(1-ik)+hx(INK)*ik)*w
# ---- far eye, drawn sharp to match the near one
EYE=eval(E('EYE','[(1206,471),(1213,461),(1228,467),(1242,481),(1231,484),(1214,482)]')); old=hr0&(np.hypot(shotx-1221,shoty-476)<26)&(col.min(2)>150)|(np.hypot((shotx-1222)/22,(shoty-478)/17)<1)&(np.isin(idx,[i+1 for i,k in enumerate(ids) if k.startswith('Eye')])|(ink0>.2)|((col.max(2)-col.min(2)<40)&(col.min(2)>120))); old=cv2.dilate(old.astype(np.uint8),np.ones((5,5)))>0; col[old]=hx(E('EYEBG','#f5cda8'))
pe=np.zeros((H_*2,W_*2),np.uint8); cv2.fillPoly(pe,[np.round((np.array(EYE)-[CX,CY])*4).astype(np.int32)],255,cv2.LINE_AA); pl=np.zeros_like(pe); cv2.polylines(pl,[np.round((np.array(EYE)-[CX,CY])*4).astype(np.int32)],True,255,5,cv2.LINE_AA); pe,pl=[cv2.resize(g(q_,1.),(W_,H_),interpolation=cv2.INTER_AREA)/255 for q_ in(pe,pl)]; col=col*(1-pe[...,None])+hx('#ffffff')*pe[...,None]; col=col*(1-pl[...,None]*.8)+hx(INK)*pl[...,None]*.8
# ---- 3D muscle and steel
s3=uvp[...,0]*1.6-.4; t3=uvp[...,1]*2-1; lob=uvp[...,2]; AA=lambda x,t,w_=.02:np.clip((x-t)/w_+.5,0,1)[...,None]; gm=lambda a,mk,sg:g(a*mk,sg)/np.maximum(g(mk,sg),1e-3); La=gm(lgt,arm.astype(np.float32),float(E('LSM','5')))
def streak(sa,sb,seed): n=np.random.RandomState(seed).randn(2400,240).astype(np.float32); n=np.r_[n[-60:],n,n[:60]]; n=cv2.GaussianBlur(n,(0,0),sigmaX=sa,sigmaY=sb)[60:-60]; n/=n.std(); return cv2.remap(n,(np.clip(s3+.4,0,1.6)/1.6*239).astype(np.float32),((t3+1)/2*2399).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
f1,f2=streak(12,3.2,1),streak(8,1.6,2); FB=float(E('FIB','1'))
RP=eval(E('RP',"[(0,'#43060e'),(.25,'#860c17'),(.36,'#c0181f'),(.52,'#ea362f'),(.86,'#ff7f69'),(1.08,'#ffd9cb')]")); tn=La-.09*np.clip((.42-s3)/.12,0,1)+FB*(.026*f1+.010*f2); C3=np.ones((H_,W_,3),np.float32)*hx(RP[0][1])
for t,k in RP[1:]: a=AA(tn,t,.014); C3=C3*(1-a)+hx(k)*a
hl=np.clip((np.abs(f2)-1.8)/.3,0,1)*(f2<0)*.5*(La>.28)*FB; C3=C3*(1-hl[...,None])+hx('#6e0a14')*hl[...,None]
ten=np.clip((float(E('TEN','.115'))-owp[...,2]*.2+float(E('TFR','.004'))*f1)/.004+.5,0,1)*arm; tl=La+.02*f1; tcol=np.ones((H_,W_,3),np.float32)*hx('#c9a596')
for t,k in((.30,'#ecd3c4'),(.52,'#fbeee2')): a=AA(tl,t,.02); tcol=tcol*(1-a)+hx(k)*a
tcol=tcol*(1-.22*np.clip((np.abs(f1)-1.7)/.3,0,1)[...,None]); C3=C3*(1-ten[...,None])+tcol*ten[...,None]
wg=float(E('CRV','.085'))*(1+.18*f1); gi=np.clip((wg-lob)/.03+.5,0,1)*arm; C3=C3*(1-gi[...,None])+hx('#16060a')*gi[...,None]
SP=[(0,'#231c25'),(.20,'#3f4350'),(.36,'#666f7e'),(.56,'#949dab'),(.80,'#ccd2da')]; Ss=np.zeros_like(lgt)
for k in np.unique(idp[stl]): mk=(idp==k).astype(np.float32); y_,x_=np.where(mk>0); a,b,c,d=max(y_.min()-6,0),y_.max()+7,max(x_.min()-6,0),x_.max()+7; k_=mk[a:b,c:d]; Ss[a:b,c:d]+=k_*gm(lgt[a:b,c:d],k_,1.8)
nm=J['n']; lb=[i+1 for i,n_ in enumerate(nm) if n_ in('lockbody','lockband','lockplate')]
if np.isin(idp,lb[:2]).any(): ly,lx=np.where(np.isin(idp,lb[:2])); qx,qy=(xx-lx.min())/np.ptp(lx),(yy-ly.min())/np.ptp(ly); fl=np.isin(idp,lb); dg=qx*.75+qy*1.05; Ss=Ss+fl*(.20*np.clip((.62-dg)/.03,0,1)-.12*np.clip((dg-1.16)/.03,0,1)+.16*np.clip((dg-.70)/.02,0,1)*np.clip((.79-dg)/.02,0,1))
CS=np.ones((H_,W_,3),np.float32)*hx(SP[0][1])
for t,k in SP[1:]: a=AA(Ss,t,.03); CS=CS*(1-a)+hx(k)*a
hv=np.array(J['cam'])@np.array([-.30,.52,.80]); sp=((nrp*2-1)@hv)/np.linalg.norm(hv); sk=np.clip((g(sp,1.2)-.972)/.008,0,1)*(lgt>.35); CS=CS*(1-sk[...,None])+hx('#f3f5f7')*sk[...,None]; CS[np.isin(idp,[i+1 for i,n_ in enumerate(nm) if n_.startswith('key')])]=hx('#0d090c'); C3=np.where(stl[...,None],CS,C3)
def edges(a): e=np.zeros((H_,W_),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
grp=idp.copy(); kk=[i+1 for i,n_ in enumerate(nm) if n_ in('keyA','keyB')]; grp[np.isin(grp,kk)]=kk[0]; ed=edges(grp)&on; zj=np.zeros((H_,W_),bool); zj[:,1:]|=np.abs(zp[:,1:]-zp[:,:-1])>.0030; zj[1:]|=np.abs(zp[1:]-zp[:-1])>.0030; ed|=zj&on
sm=g(on,2.2)>.5; on2=sm; sil=on2&(cv2.erode(on2.astype(np.uint8),np.ones((3,3)))==0); wd=lambda e:cv2.distanceTransform((~e).astype(np.uint8),2,5); dkk=np.clip(.55-g(lgt,8),0,.4)/.4; LW=float(E('LW','1'))
i1=np.clip(LW*(3.6+2.4*dkk)-wd(ed)+.5,0,1); i2=np.clip(LW*(8.5+4.*dkk)-wd(sil)+.5,0,1); inkk=np.maximum(i1,i2)*on2; C3=np.where((on2&~on)[...,None],hx(INK),C3); C3=C3*(1-inkk[...,None])+hx(INK)*inkk[...,None]; a3=np.clip((g(on,2.2)-.5)/.35+.5,0,1)
out=np.ones((H_,W_,3),np.float32)*BG; out=out*(1-al[...,None])+col*al[...,None]; out=out*(1-a3[...,None])+C3*a3[...,None]
o=cv2.resize(out,(1920,1080),interpolation=cv2.INTER_AREA)
FT=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Poppins-ExtraBoldItalic' in l or 'Poppins-BoldItalic' in l][0]; tm=Image.new('L',(3840,2160)); td=ImageDraw.Draw(tm)
for t_,x_,y_,fz in eval(E('WORDS','[("WON\'T",64,815,134),("GROW",64,950,134)]')): td.text((x_*2,y_*2),t_,font=ImageFont.truetype(FT,fz*2),fill=255,anchor='lm')
tm=np.asarray(tm.resize((1920,1080),Image.LANCZOS)).astype(np.float32)/255; o=o*(1-tm[...,None])+hx('#101418')*tm[...,None]; cv2.imwrite(sys.argv[1],np.clip(o+.5,0,255).astype(np.uint8))
