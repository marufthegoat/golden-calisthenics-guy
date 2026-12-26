# paints the 3D forearm, chain and lock (rig/c3_*) in his own ink and tones. Run inside thumb_a.py after muscle_paint.py
J3=json.load(open('rig/c3.json')); X0,Y0,X1,Y1=J3['box']; rd3=lambda n:cv2.imread('rig/c3_%s.png'%n,-1)[...,::-1].astype(np.float32)/65535; idp=np.round(rd3('id')[...,0]*200).astype(int); uvp,owp,nrp,lgt,zp=rd3('uv'),rd3('own'),rd3('n'),rd3('l').mean(2),rd3('z')[...,0]; h3,w3=idp.shape; arm3=idp==1; stl=idp>1; on=idp>0; EL=lambda q:cv2.getStructuringElement(2,(q,q))
s3=uvp[...,0]*1.5-.2; t3=uvp[...,1]*2-1; lob3=uvp[...,2]; pinch=owp[...,2]*.2
AA=lambda x,t,w_=.02:np.clip((x-t)/w_+.5,0,1)[...,None]
# light, smoothed inside each material only
gm=lambda a,mk,sg:g(a*mk,sg)/np.maximum(g(mk,sg),1e-3); La=gm(lgt,arm3.astype(np.float32),5.0); 
if os.environ.get('DBG'): print('light',np.percentile(lgt[arm3],[2,20,40,60,80,95]).round(3),np.percentile(lgt[stl],[2,20,40,60,80,95]).round(3))
rs=np.random.RandomState(8)
def streak(sa,sb,seed):                                                         # hairline noise that runs along the muscle and wraps with it
    n=np.random.RandomState(seed).randn(2400,220).astype(np.float32); n=np.r_[n[-60:],n,n[:60]]; n=cv2.GaussianBlur(n,(0,0),sigmaX=sa,sigmaY=sb)[60:-60]; n/=n.std(); return cv2.remap(n,(np.clip(s3+.2,0,1.5)/1.5*219).astype(np.float32),((t3+1)/2*2399).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
f1,f2=streak(11,2.0,1),streak(7,1.1,2)
RP=[(0,'#43060e'),(.315,'#860c17'),(.435,'#c0181f'),(.575,'#ea362f'),(.765,'#ff7f69'),(.885,'#ffd9cb')]; RP=[(float(a),b) for a,b in eval(os.environ.get('RP',repr(RP)))]
tn=La+.030*f1+.016*f2+.05*np.clip(lob3-.6,0,1); C3=np.ones((h3,w3,3),np.float32)*hx(RP[0][1])
for t_,k in RP[1:]: a_=AA(tn+(.012*f2 if t_>.6 else 0),t_,.016); C3=C3*(1-a_)+hx(k)*a_
hr3=np.clip((np.abs(f2)-1.75)/.3,0,1)*(f2<0)*.55*(La>.3); C3=C3*(1-hr3[...,None])+hx('#6e0a14')*hr3[...,None]
# pale tendon creeping in at the wrist end
td=np.clip((s3-.90-.055*f1-.04*f2)/.05,0,1)*np.clip((lob3-.25)/.3,0,1); tc=hx('#c79a8c')*(1-AA(La,.42))+hx('#f3dccd')*AA(La,.42); C3=C3*(1-td[...,None])+tc*td[...,None]
wg=.10+.07*np.clip(1-np.abs(s3-.45)/.6,0,1)+.02*f1; gi=np.clip((wg-lob3)/.03+.5,0,1)*np.clip((1.03-s3)/.12,0,1)*np.clip((s3-.07)/.10,0,1); C3=C3*(1-gi[...,None])+hx('#16060a')*gi[...,None]
# steel: same number of tones, warm in the shadows because red sits next to it
SP=[(0,'#231c25'),(.27,'#3f4350'),(.42,'#666f7e'),(.60,'#949dab'),(.80,'#ccd2da')]; Ls3=np.zeros_like(lgt)
for q in np.unique(idp[stl]): mk=(idp==q).astype(np.float32); y_,x_=np.where(mk>0); a,b,c__,d=max(y_.min()-6,0),y_.max()+7,max(x_.min()-6,0),x_.max()+7; k_=mk[a:b,c__:d]; Ls3[a:b,c__:d]+=k_*gm(lgt[a:b,c__:d],k_,1.6)
lb=[i+1 for i,n_ in enumerate(J3['n']) if n_ in('lockbody','lockband','lockplate')]; ly,lx=np.where(np.isin(idp,lb[:2])); qx,qy=(np.mgrid[:h3,:w3][1]-lx.min())/np.ptp(lx),(np.mgrid[:h3,:w3][0]-ly.min())/np.ptp(ly); fl3=np.isin(idp,lb); dgn=qx*.75+qy*1.05; Ls3=Ls3+fl3*(.17*np.clip((.66-dgn)/.03,0,1)-.13*np.clip((dgn-1.16)/.03,0,1)+.16*np.clip((dgn-.74)/.02,0,1)*np.clip((.82-dgn)/.02,0,1))      # the steel face catches the light in clean planes
CS=np.ones((h3,w3,3),np.float32)*hx(SP[0][1])
for t_,k in SP[1:]: a_=AA(Ls3,t_,.03); CS=CS*(1-a_)+hx(k)*a_
nm3=nrp*2-1; cam=np.array(J3['cam']); hv=cam@np.array([-.30,.52,.80]); sp=(nm3@hv)/np.linalg.norm(hv); spk=np.clip((g(sp,1.)-.975)/.008,0,1)*(lgt>.45); CS=CS*(1-spk[...,None])+hx('#f3f5f7')*spk[...,None]; key=np.isin(idp,[i+1 for i,n_ in enumerate(J3['n']) if n_.startswith('key')]); CS[key]=hx('#0d090c')
C3=np.where(stl[...,None],CS,C3)
# ink: outline, overlaps, creases. Heavier on the side away from the light
def edges(a): e_=np.zeros((h3,w3),bool); e_[:,1:]|=a[:,1:]!=a[:,:-1]; e_[1:]|=a[1:]!=a[:-1]; return e_
grp=idp.copy(); lp=[i+1 for i,n_ in enumerate(J3['n']) if n_ in('keyA','keyB')]; grp[np.isin(grp,lp)]=lp[0]; ed=edges(grp)&on; zj=np.zeros((h3,w3),bool); zj[:,1:]|=np.abs(zp[:,1:]-zp[:,:-1])>.0022; zj[1:]|=np.abs(zp[1:]-zp[:-1])>.0022; ed|=zj&on
sil=on&(cv2.erode(on.astype(np.uint8),np.ones((3,3)))==0); wd=lambda e_:cv2.distanceTransform((~e_).astype(np.uint8),2,5); hv_=np.clip(.62-g(lgt,6),0,.4)/.4
ed&=~(arm3&(s3<.14)); dk=np.clip((3.0+2.4*hv_)-wd(ed)+.5,0,1); do_=np.clip((8.0+4.*hv_)-wd(sil)+.5,0,1); inkk=np.maximum(dk,do_)*on; C3=C3*(1-inkk[...,None])+hx('#120709')*inkk[...,None]
a3=on.astype(np.float32); fe=np.clip((s3-.03+.028*f1+.012*f2)/.045,0,1)*np.clip((1.035-s3+.030*f1+.014*f2)/.045,0,1); a3=np.where(arm3,a3*fe,a3)
dn2=lambda a:cv2.resize(a,(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA); P3=dn2(C3*a3[...,None]); a3=dn2(a3); on1=dn2(on.astype(np.float32))
kb=np.clip((s-.62)/.06,0,1)*g(fg&(s<1.3)&(r>lo-20)&(r<hi+20),1.); col=col*(1-kb[...,None])+col_sk*kb[...,None]
er=((s>.082)&(s<=.21)&(r>hi-46)&(r<hi+16))|(s>.20)&(s<.93)&(r>lo-14)&(r<hi+14); er=g(er,1.2); full=np.zeros((hh,ww),np.float32); full[Y0:Y1,X0:X1]=on1; inb=np.zeros((hh,ww),np.float32); inb[Y0:Y1,X0:X1]=1; al=al*(1-er*(1-np.clip(full*1.5,0,1)))
lowk=np.where((s<.235),np.clip((r-lo+4)/9,0,1),1.)[Y0:Y1,X0:X1].astype(np.float32); stl1=dn2(stl.astype(np.float32)); inn=np.clip((np.minimum(r-lo,hi-r)-7)/4,0,1); wq=np.clip((s-1.0)/.06,0,1); lowk=np.maximum(np.minimum(g(lowk,2.),(1-wq*(1-inn))[Y0:Y1,X0:X1]),stl1); a3=a3*lowk; P3=P3*lowk[...,None]; A3=np.zeros((hh,ww),np.float32); A3[Y0:Y1,X0:X1]=a3; Q3=np.zeros((hh,ww,3),np.float32); Q3[Y0:Y1,X0:X1]=P3
# soft contact shade where the arm goes back into skin
num=col*(al*(1-A3))[...,None]+Q3; al=al*(1-A3)+A3; col=num/np.maximum(al,1e-3)[...,None]

ym,xm=834,1152; bx=col[ym-60:ym+60,xm-80:xm+80].clip(0,255).astype(np.uint8); mk=np.zeros(bx.shape[:2],np.uint8); cv2.ellipse(mk,(80,60),(24,9),24,0,360,255,-1); mk=cv2.dilate(((bx.max(2)<95)&(mk>0)).astype(np.uint8),np.ones((5,5))); col[ym-60:ym+60,xm-80:xm+80]=np.where(mk[...,None]>0,cv2.inpaint(bx,mk,4,cv2.INPAINT_TELEA),col[ym-60:ym+60,xm-80:xm+80])      # one stray fleck
