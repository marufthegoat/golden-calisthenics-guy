# paints the 3D tape measure (rig/tp_*) onto the finished thumbnail in his own flat tones and ink.  python3 tape_ink.py in.png out.png [prefix]
import sys,json,glob,subprocess,cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
pre=sys.argv[3] if len(sys.argv)>3 else 'rig/tp'; J=json.load(open(pre+'.json')); rd=lambda n:cv2.imread(pre+'_%s.png'%n,-1)[...,::-1].astype(np.float32)/65535; H,W=2160,3840
fit=lambda a,m:cv2.resize(a,(W,H),interpolation=m); uv=fit(rd('uv'),0); l1=fit(rd('l'),1).mean(2); l0=fit(rd('l0'),1).mean(2); z=fit(rd('z')[...,0],0); on=uv[...,2]>.2; back=uv[...,2]>.7
g=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s); hx=lambda c:np.array([int(c[k:k+2],16) for k in(5,3,1)],np.float32); INK='#120b0b'
# printed face: 1 mm = 10 px. Inch lines, halves, quarters, numbers; steel tips at both ends
Q=10; LN,WD=J['len'],J['wd']; tw,th=int(LN*Q),int(WD*Q); im=Image.new('L',(tw,th),0); d=ImageDraw.Draw(im)
FT=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Poppins-ExtraBold.' in l or 'Poppins-Bold.' in l][0]; f=ImageFont.truetype(FT,int(th*.58))
for k in range(1,int(LN/25.4*4)+1):
    x=k*25.4/4*Q; L_={0:1.,2:.25}.get(k%4,.17)*th; b_=9 if k%4==0 else 6.5
    if x<13*Q or x>tw-13*Q: continue
    d.rectangle([x-b_,0,x+b_,L_],fill=255)
    if k%4==0 and x-25.4*Q*.5>13*Q: t=Image.new('L',(260,th),0); ImageDraw.Draw(t).text((130,th*.36),str(k//4),font=f,fill=255,anchor='mm'); t=t.rotate(180); im.paste(255,(int(x-25.4*Q*.5-130),0),t)
prt=np.asarray(im).astype(np.float32)/255; mu,mv=uv[...,0]*(tw-1),(1-uv[...,1])*(th-1); mk=cv2.remap(prt,mu.astype(np.float32),mv.astype(np.float32),1)*on*(~back); steel=on&((uv[...,0]*LN<11)|(uv[...,0]*LN>LN-11))
# flat tones, crisp steps
o1=on.astype(np.float32); Ls=g(l1*o1,7)/np.maximum(g(o1,7),1e-3); fr=on&~back; print('tape light',np.percentile(Ls[fr],[5,25,50,75,95]).round(2)); A=lambda t,w=.012:np.clip((Ls-t)/w+.5,0,1)[...,None]
def tones(p): C=np.ones((H,W,3),np.float32)*hx(p[0][1]); 
def tones(p):
    C=np.ones((H,W,3),np.float32)*hx(p[0][1])
    for t,k in p[1:]: C=C*(1-A(t))+hx(k)*A(t)
    return C
C=tones([(0,'#b9802a'),(.33,'#e0a934'),(.47,'#f7cb4a'),(.86,'#ffe596')]); CB=tones([(0,'#8a5a22'),(.33,'#a9742c'),(.50,'#c8933a')]); CS=tones([(0,'#5f6470'),(.33,'#868d99'),(.47,'#b4bac4'),(.80,'#e4e7eb')])
C=C*(1-mk[...,None])+hx('#1a1210')*mk[...,None]; C=np.where(back[...,None],CB,C); C=np.where(steel[...,None],CS,C)
sl=np.abs(uv[...,0]*LN-11)<.45; sl|=np.abs(uv[...,0]*LN-(LN-11))<.45; C[sl&on]=hx(INK)
# ink: his outline weight outside and where the tape passes over itself
e=np.zeros((H,W),bool); q=on.astype(int)+back; e[:,1:]|=q[:,1:]!=q[:,:-1]; e[1:]|=q[1:]!=q[:-1]; zj=np.zeros((H,W),bool); du=np.abs(uv[...,0][:,1:]-uv[...,0][:,:-1])*LN>25; zj[:,1:]|=du&on[:,1:]&on[:,:-1]; du=np.abs(uv[...,0][1:]-uv[...,0][:-1])*LN>25; zj[1:]|=du&on[1:]&on[:-1]
dist=lambda m:cv2.distanceTransform((~m).astype(np.uint8),2,5); ink=np.maximum(np.clip(5.6-dist(e)+.5,0,1),np.clip(3.8-dist(zj)+.5,0,1)); ink=np.clip(g(ink,1.1)*1.3-.12,0,1)
# shadow it throws on his arm: same warm, hard-edged shade as the rest of him
base=cv2.resize(cv2.imread(sys.argv[1]),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); bg=base[10,2000]; fig=np.abs(base-bg).max(2)>14; body=(z>.001)&~on; bm=body.astype(np.float32); rt=g((l1/np.maximum(l0,.02))*bm,4)/np.maximum(g(bm,4),1e-3); sh=np.clip((.90-rt)/.06,0,1)*body*fig; rg=(on&(uv[...,0]*LN<J['ring']+6)).astype(np.uint8); cs=np.zeros_like(rg)
for k in range(0,23,2): cs=np.maximum(cs,cv2.warpAffine(rg,np.float32([[1,0,k*.75],[0,1,k]]),(W,H),flags=0))      # contact shadow, away from the light
sh=np.maximum(sh,cs*body*fig); sh=g(sh,1.4)
o=base*(1-sh[...,None]*(1-np.array([.42,.46,.58],np.float32))); al=o1; o=o*(1-al[...,None])+C*al[...,None]; o=o*(1-ink[...,None])+hx(INK)*ink[...,None]
cv2.imwrite(sys.argv[2],cv2.resize(o.clip(0,255),(1920,1080),interpolation=cv2.INTER_AREA).round().astype(np.uint8))
