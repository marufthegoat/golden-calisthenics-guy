# gold art -> skin tone, in seconds: python3 skin_tone.py base in.png out.png   (base gives the part map; run after anime_ink.py)
import sys,json,cv2,numpy as np
base,fi,fo=sys.argv[1:4]; im=cv2.imread(fi).astype(np.float32); H,W=im.shape[:2]; k=H/3000 if H>3000 else .85
d=cv2.resize(cv2.imread(base+'_id.png'),(W,H),interpolation=cv2.INTER_NEAREST).astype(int); ids=json.load(open(base+'_ids.json')); idx=np.round((d[...,2]-4)/8).astype(int)+32*np.round((d[...,1]-4)/8).astype(int)+1024*np.round((np.maximum(d[...,0],4)-4)/8).astype(int); idx[d.sum(2)<8]=0
hair=idx==ids.index('Hair')+1; hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
B,G,R=im[...,0],im[...,1],im[...,2]; L=.114*B+.587*G+.299*R; gold=((R-B)>.24*np.maximum(R,1))&(R>34)&~hair
# thin hair shadows running down the cheek read as scars: close them, well away from any drawn edge
hd=(idx==ids.index('HeadMerged')+1); ey=idx==ids.index('EyeL')+1
if ey.sum()>150*k*k:
    yb=np.where(ey)[0].max(); safe=cv2.erode(cv2.copyMakeBorder(((hd|ey).astype(np.uint8)),1,1,1,1,cv2.BORDER_CONSTANT),np.ones((3,3),np.uint8),iterations=int(13*k))[1:-1,1:-1]>0; safe[:int(yb-6*k)]=False; q=int(27*k)|1
    cl=cv2.morphologyEx(np.where(hd,L,0).astype(np.float32),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(q,3))); cl=cv2.GaussianBlur(cl,(0,0),2.5*k); w=cv2.GaussianBlur(safe.astype(np.float32),(0,0),3*k)*safe; L=L*(1-w)+np.maximum(L,cl)*w
# a little more punch in the form (abs, chin, ribs), measured with the ink lines left out so nothing glows
m=(gold&(L>62)).astype(np.float32); g=lambda a,s:cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H)); n=lambda s:g(L*m,s)/np.maximum(g(m,s),1e-2)
det=np.clip(n(6*k)-n(44*k),-34,24); L2=L+np.where(m>0,det*.75,0)
A=[(0,'#120907'),(14,'#160b08'),(48,'#4a1f1a'),(74,'#7c4236'),(92,'#985a47'),(114,'#bb785e'),(130,'#cb8b6d'),(150,'#dfa27f'),(172,'#efb892'),(190,'#f5c8a5'),(212,'#fad8ba'),(238,'#fff0df'),(255,'#ffffff')]
x=np.array([a for a,_ in A],float); lut=np.stack([np.interp(np.arange(256),x,[hx(h)[c] for _,h in A]) for c in range(3)],1).astype(np.float32); o=lut[np.clip(L2,0,255).astype(np.uint8)]
red=np.clip((R/np.maximum(G,1)-1.58)/.22,0,1)*(L>95)*(L<165); o=o*(1-.28*red[...,None])+hx('#dd7257')*.28*red[...,None]      # warm blood tone where light turns to shadow
out=np.where(gold[...,None],o,im); hl=L[...,None]*np.array([1.22,1.0,.90],np.float32); out=np.where(hair[...,None],hl,out)      # hair glints go cool instead of gold
sh=(idx==ids.index('Shorts')+1)&(L>25)&(L<48); out=np.where(cv2.GaussianBlur(sh.astype(np.float32),(0,0),1)[...,None]>.5,hx('#16181e'),out)      # plain cloth, no blotches
bg=hx('#f4efe6'); out_=cv2.dilate((idx>0).astype(np.uint8),np.ones((3,3),np.uint8))==0; t=np.clip(L/ (.114*bg[0]+.587*bg[1]+.299*bg[2]),0,1)[...,None]; out=np.where(out_[...,None],hx('#dbe3e8')*t+hx('#100a06')*(1-t)*1.0,out)
# the chest throws a short soft-ended shadow on the stomach under it
pc=np.isin(idx,[i+1 for i,q in enumerate(ids) if 'pectoralis major' in q]); bl=np.isin(idx,[i+1 for i,q in enumerate(ids) if any(w in q.lower() for w in('rectus abdominis','abdominal','oblique','serratus'))])
if pc.sum()>400*k*k:
    h=int(.055*np.ptp(np.where(pc)[0])*1.7); a1=cv2.morphologyEx(pc.astype(np.uint8),cv2.MORPH_OPEN,np.ones((int(9*k)|1,)*2,np.uint8)); K=np.zeros((2*h+1,1),np.uint8); K[:h+1]=1; K=K[::-1] if 0 else K
    s_=cv2.dilate(a1,K,anchor=(0,h)); s_=cv2.GaussianBlur(s_.astype(np.float32),(0,0),7*k); s_=np.clip((s_-.42)/.16,0,1)*bl; s_=cv2.GaussianBlur(s_,(0,0),1.6*k)*bl
    s_=s_*np.clip((L2-92)/40,0,1)*(gold); shd=lut[np.clip(L2*.78,0,255).astype(np.uint8)]; out=out*(1-s_[...,None])+shd*s_[...,None]
cv2.imwrite(fo,np.clip(out,0,255).astype(np.uint8))
