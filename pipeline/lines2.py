import cv2, numpy as np, sys
base=sys.argv[1]; out=sys.argv[2]; TH=float(sys.argv[3]) if len(sys.argv)>3 else 0.35
img=cv2.imread(base+'.png'); idm=cv2.imread(base+'_id.png')
MB=int(sys.argv[6]) if len(sys.argv)>6 else 1
if MB>1: idm=cv2.medianBlur(idm,MB)
idm=idm.astype(np.int32)
key=(idm[...,2]//8)+((idm[...,1]//8)<<5)+((idm[...,0]//8)<<10)
fg=key!=key[0,0]
import json as _j, os as _o
if _o.path.exists(base+'_ids.json'):
    _ids=_j.load(open(base+'_ids.json')); _hk=[i+1 for i,n in enumerate(_ids) if str(n).startswith('Hair')]
    if _hk: key=np.where(np.isin(key,_hk),_hk[0],key)
diff=np.zeros(key.shape,bool)
_HG=np.zeros(key.shape,bool); _NG=np.zeros(key.shape,bool)
if _o.path.exists(base+'_ids.json'):
    _ids2=_j.load(open(base+'_ids.json'))
    _hk2=[i+1 for i,n in enumerate(_ids2) if str(n) in ('HeadMerged','PlanarHead')]
    _nk2=[i+1 for i,n in enumerate(_ids2) if any(k in str(n).lower() for k in ['sternocleido','trapezius','splenius','semispinalis','levator scapulae','neckfill'])]
    _HG=np.isin(key,_hk2); _NG=np.isin(key,_nk2)
    _FK=['carpi','digitorum','pollicis','digiti','indicis','brachioradialis','radius','ulna','palmaris','retinaculum','pronator','supinator','anconeus']
    _HG=_HG|np.isin(key,[i+1 for i,n in enumerate(_ids2) if str(n).startswith('HandMerged')])
    _NG=_NG|np.isin(key,[i+1 for i,n in enumerate(_ids2) if any(k in str(n).lower() for k in _FK)])
    _QG=np.isin(key,[i+1 for i,n in enumerate(_ids2) if any(k in str(n).lower() for k in ['linea alba','rectus sheath','aponeurosis'])])
    _OB=np.isin(key,[i+1 for i,n in enumerate(_ids2) if 'external oblique' in str(n).lower()]); _SH=np.isin(key,[i+1 for i,n in enumerate(_ids2) if 'rectus sheath' in str(n).lower()])
    import re as _re
    _pair=np.zeros(len(_ids2)+2,np.int64)
    _bn={}
    for i,n in enumerate(_ids2):
        b=_re.sub(r'\b(left|right)\b','',str(n).lower()).strip()
        _bn.setdefault(b,len(_bn)+1); _pair[i+1]=_bn[b]
    _PK=_pair[np.clip(key,0,len(_ids2)+1)]
if __import__('os').environ.get('LGROUP') and _o.path.exists(base+'_ids.json'):
    GR=[('brrad',['brachioradialis','extensor carpi radialis']),('forearm',['HandMerged','carpi','digitorum','pollicis','digiti minimi','indicis','palmaris','pronator','supinator','anconeus','retinaculum of','radius','ulna','opponens','lumbrical of','interosse','thenar']),
        ('shorts',['ShortsHip','ShortsLeg']),('pecL',['left pectoralis major']),('pecR',['right pectoralis major']),('delt',['deltoid']),('bic',['biceps brachii']),('brach',['brachialis','coracobrachialis']),('tri',['triceps']),
        ('abs',['rectus abdominis','linea alba','rectus sheath','pyramidalis']),('obl',['external oblique','internal oblique','transversus abdominis']),
        ('serr',['serratus anterior']),('lat',['latissimus','teres major']),('trap',['trapezius']),
        ('neck',['neckfill','sternocleido','splenius','scalen','levator scapulae','omohyoid','sternohyoid','sternothyroid','platysma','thyrohyoid','digastric','mylohyoid','stylohyoid','longus colli','semispinalis capitis']),
        ('rotc',['infraspinatus','teres minor','supraspinatus','rhomboid','subscapularis']),
        ('spine',['erector','spinalis','longissimus','iliocostalis','thoracolumbar','multifidus','serratus posterior']),
        ('quad',['vastus lateralis','tensor fasciae','iliotibial']),('quadrf',['rectus femoris']),('quadvm',['vastus medialis','vastus intermedius']),('add',['adductor','gracilis','pectineus']),('sart',['sartorius']),('ham',['biceps femoris','semitend','semimembran']),
        ('glute',['gluteus','piriformis']),('calf',['gastrocnemius','plantaris']),('sol',['soleus']),
        ('shin',['tibialis anterior','extensor digitorum longus','extensor hallucis longus','fibularis','peroneus','tibia']),
        ('foot',['of left foot','of right foot','hallucis brevis','calcane','talus','metatars','toe','cuboid','navicular','cuneiform','extensor digitorum brevis','abductor hallucis'])]
    _gid=np.zeros(len(_ids2)+2,np.int64)
    for i,n in enumerate(_ids2):
        nl=str(n).lower(); g=None
        for gi,(gn,ks) in enumerate(GR):
            if any(k.lower() in nl for k in ks): g=gi; break
        _gid[i+1]=(100000+g) if g is not None else (i+1)
    _gid[0]=0
    _GK=_gid[np.clip(key,0,len(_ids2)+1)]
    _PK=np.where(_GK>=100000,_GK,_PK)
for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
    k2=np.roll(np.roll(key,dy,0),dx,1); h2=np.roll(np.roll(_HG,dy,0),dx,1); n2=np.roll(np.roll(_NG,dy,0),dx,1)
    _pk2=np.roll(np.roll(_PK,dy,0),dx,1) if '_PK' in dir() else None
    _same=(_pk2==_PK)&(_PK>0) if _pk2 is not None else False
    q2=np.roll(np.roll(_QG,dy,0),dx,1)
    ob2=np.roll(np.roll(_OB,dy,0),dx,1); sh2=np.roll(np.roll(_SH,dy,0),dx,1); _obsh=(_OB&sh2)|(_SH&ob2)
    diff|=(k2!=key)&~((_HG&n2)|(_NG&h2))&~_same&((~_QG&~q2)|_obsh)
vals,cnt=np.unique(key,return_counts=True); area=dict(zip(vals.tolist(),cnt.tolist()))
SMALLA=int(__import__('os').environ.get('SMALLA','900'))
small=np.vectorize(lambda k: area[k]<SMALLA)(key)
small=cv2.dilate(small.astype(np.uint8),np.ones((5,5),np.uint8))>0
small[:450,:]=False
diff&=~small
LW=int(__import__('os').environ.get('LW','3'))
inner=((diff&fg).astype(np.uint8) if LW<=1 else cv2.dilate((diff&fg).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(LW,LW))))>0
# crease lines from normals: concave valleys only
n=cv2.imread(base+'_n.png').astype(np.float32)/255*2-1; n=n[...,::-1]
n=cv2.GaussianBlur(n,(0,0),1.5)
# divergence of normal x,z(screen x) and y: concave where divergence negative
nx=n[...,0]; ny=-n[...,2]
div=cv2.Sobel(nx,cv2.CV_32F,1,0,ksize=5)/32+cv2.Sobel(ny,cv2.CV_32F,0,1,ksize=5)/32
crease=(div<-TH)&fg
crease=cv2.morphologyEx(crease.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
lab,stats=cv2.connectedComponentsWithStats(crease)[1:3]
keep=np.zeros_like(crease)
for i in range(1,stats.shape[0]):
    if stats[i,4]>=60: keep[lab==i]=1
fgm=cv2.morphologyEx(fg.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
outer=cv2.dilate(fgm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))-cv2.erode(fgm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
HR=int(sys.argv[7]) if len(sys.argv)>7 else 0
if HR>0:
    inner[:HR,:]=False; keep[:HR,:]=0
if __import__('os').environ.get('LSTAT'):
    print('inner px',int((inner&fg).sum()))
    _ex=np.isin(key,[0]+[i+1 for i,n in enumerate(_ids2) if str(n).startswith('Hair') or str(n) in ('HeadMerged','PlanarHead','External ear')])
    _ex=cv2.dilate(_ex.astype(np.uint8),np.ones((5,5),np.uint8))>0
    print('body inner px',int((inner&fg&~_ex).sum()))
    if _o.path.exists(base+'_ids.json'):
        from collections import Counter
        ky=_PK if '_PK' in dir() else key; C=Counter()
        k2=np.roll(ky,1,1); m=(k2!=ky)&diff&fg
        for a_,b_ in zip(ky[m].tolist(),k2[m].tolist()): C[(min(a_,b_),max(a_,b_))]+=1
        def nm_(k):
            if k>=100000: return GR[k-100000][0]
            idx=np.where(_PK==k) if False else None
            return [str(_ids2[i]) for i in range(len(_ids2)) if _pair[i+1]==k][:1]
        inv={}
        for i,n in enumerate(_ids2):
            pk=_PK.flat[0] # dummy
        print([(nm_(a_),nm_(b_),c) for (a_,b_),c in C.most_common(25)])
res=img.copy()
CREASE=sys.argv[4] if len(sys.argv)>4 else 'all'
if CREASE=='none': keep[:]=0
if CREASE=='abs' and _o.path.exists(base+'_ids.json'):
    _la=np.isin(key,[i+1 for i,n in enumerate(_ids2) if str(n)=='Linea alba'])
    _ys=np.where(_la)[0]
    if len(_ys):
        _d=int(max(8,(_ys.max()-_ys.min())*float(__import__('os').environ.get('ABW','0.26'))))
        _am=cv2.dilate(_la.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*_d+1,9)))
        _ok=np.isin(key,[i+1 for i,n in enumerate(_ids2) if any(k in str(n).lower() for k in ['rectus abdominis','linea alba','rectus sheath','external oblique'])])
        _am=_am*_ok
    else: _am=np.zeros_like(keep)
    keep=keep*_am
    if len(_ys): keep=keep*(1-cv2.dilate(_la.astype(np.uint8),np.ones((9,9),np.uint8)))
    keep=cv2.morphologyEx(keep.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    _lb,_st=cv2.connectedComponentsWithStats(keep)[1:3]; _k2=np.zeros_like(keep)
    _cm=int(__import__('os').environ.get('CMIN','180'))
    for i in range(1,_st.shape[0]):
        if _st[i,4]>=_cm: _k2[_lb==i]=1
    keep=_k2
    _CL=np.zeros_like(keep)
    if len(_ys):
        _pts=[]
        for yy in range(_ys.min(),_ys.max()+1,4):
            xx=np.where(_la[yy])[0]
            if len(xx)>=2: _pts.append((int(xx.mean()),yy))
        if len(_pts)>4:
            _p=np.array(_pts,np.float32); _p[:,0]=cv2.GaussianBlur(_p[:,0].reshape(-1,1),(1,9),0).ravel()
            n_=len(_p); a0,a1=int(n_*0.04),int(n_*0.9)
            cv2.polylines(_CL,[_p[a0:a1].astype(np.int32).reshape(-1,1,2)],False,1,max(2,LW_ if 'LW_' in dir() else 3),cv2.LINE_AA)
    keep=np.maximum(cv2.dilate(keep,np.ones((2,2),np.uint8)),_CL)
if CREASE.startswith('box'):
    x0,x1,y0,y1=[int(v) for v in CREASE[3:].split(':')]; mk=np.zeros_like(keep); mk[y0:y1,x0:x1]=1; keep=keep*mk
LC=tuple(int(x) for x in (sys.argv[5].split(',') if len(sys.argv)>5 else '20,20,20'.split(',')))
_cc=__import__('os').environ.get('CREASEC'); _cx=int(__import__('os').environ.get('CREASEX','0'))
if _cx: keep[:,_cx-7:_cx+8]=0
res[keep>0]=tuple(int(v) for v in _cc.split(',')) if _cc else LC; res[inner]=LC; res[outer>0]=(10,10,10)
cv2.imwrite(out,res)
