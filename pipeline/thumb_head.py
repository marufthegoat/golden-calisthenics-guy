# puts the new head into the approved thumbnail drawing: rig/t2_* (double-size shot) + rig/th_* (approved body and fist) -> rig/tc_*.  python3 thumb_head.py
import cv2,json,numpy as np,cairocffi as cairo
S=cv2.imread('rig/t2_s.png'); X0,Y0,W,H=2040,540,920,760; c=S[Y0:Y0+H,X0:X0+W].copy(); BASE,T1,T2=[np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32) for h in('#0a0b0f','#151821','#2a303f')]
n,l,st,_=cv2.connectedComponentsWithStats((c.min(2)>150).astype(np.uint8))      # white dots where strands meet
for i in range(1,n):
    if st[i,4]<220 and np.ptp(c[l==i].astype(int).mean(0))<30: c[cv2.dilate((l==i).astype(np.uint8),np.ones((5,5)))>0]=BASE
def layer(P):
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); q=cairo.Context(s)
    for a,b,d,k1,k2 in P:                                                       # root, tip, root, how far each side bows out
        a,b,d=[np.array(v,float) for v in(a,b,d)]; q.move_to(*a)
        for p,r,k in((a,b,k1),(b,d,k2)): v=r-p; m=(p+r)/2+np.array([v[1],-v[0]])*k; q.curve_to(*(p+(m-p)*2/3),*(r+(m-r)*2/3),*r)
        q.close_path(); q.fill()
    s.flush(); return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,s.get_stride())[:,:W].astype(np.float32)[...,None]/255
# they fall away from the crown on both sides: big, small, big, never straight up
L=[((345,118),(226,172),(262,200),-.14,.10),((276,170),(184,262),(222,275),-.12,.10),((300,140),(252,146),(272,178),-.10,.06),((228,238),(176,312),(214,318),-.10,.08),((500,84),(372,66),(404,108),-.12,.10),((440,82),(338,82),(372,118),-.08,.06)]
R=[((498,84),(612,112),(570,142),.14,-.10),((560,100),(690,164),(642,182),.13,-.10),((640,140),(742,186),(700,218),.12,-.08),((610,122),(664,132),(640,162),.10,-.06)]
P=L+R; m=layer(P); o=c*(1-m)+BASE*m
ln=[(np.array(a)*.55+np.array(d)*.45,np.array(b)*.80+(np.array(a)+np.array(d))*.10,np.array(a)*.15+np.array(d)*.85,k1*.7,-k1*.2) for a,b,d,k1,k2 in(P[0],P[1],P[4],P[7],P[8])]; t=layer(ln)*m; o=o*(1-t)+T1*t
hr=((o.max(2)<75)&(o[...,0]>=o[...,2]-4)).astype(np.uint8); hr[:,:200]=0; hr[260:]=0; cl=cv2.morphologyEx(hr,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(13,13))); n,l,st,_=cv2.connectedComponentsWithStats(((cl>0)&(hr==0)).astype(np.uint8)); fillm=(cl>0)&(hr==0)&(np.mgrid[:H,:W][0]<235)&(np.mgrid[:H,:W][1]>560); o[cv2.dilate(fillm.astype(np.uint8),np.ones((3,3)))>0]=BASE      # slivers left between a tuft and the hair
S[Y0:Y0+H,X0:X0+W]=np.clip(o+.5,0,255).astype(np.uint8); s1=cv2.resize(S,(2240,1260),interpolation=cv2.INTER_AREA)
b=np.zeros((1260,2240),np.float32); cv2.rectangle(b,(1050,285),(1482,650),1,-1); f=cv2.GaussianBlur(b,(0,0),4)[...,None]; cv2.imwrite('rig/tc_s.png',(cv2.imread('rig/th_s.png')*(1-f)+s1*f+.5).astype(np.uint8))
i0,i1=cv2.imread('rig/th_id.png'),cv2.imread('rig/tn_id.png'); i0[b>0]=i1[b>0]; k=json.load(open('rig/th_ids.json')).index('Hair')+1; full=np.zeros((2520,4480),np.float32); full[Y0:Y0+H,X0:X0+W]=m[...,0]; i0[cv2.resize(full,(2240,1260),interpolation=cv2.INTER_AREA)>.4]=[((k>>10)&31)*8+4,((k>>5)&31)*8+4,(k&31)*8+4]; cv2.imwrite('rig/tc_id.png',i0)
