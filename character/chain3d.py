# real 3D: swollen forearm muscles, chain links that go round it, a lock. Same pose and camera as the punch thumbnail.  python3 chain3d.py outprefix
import sys,os; OUTP=os.path.abspath(sys.argv[1])
P_="TH5"; C_="{'az':35,'el':0,'pos':(0.12,-0.633,1.192),'look':(-0.055,-0.216,1.418),'lens':14.6,'roll':0,'res':(2240,1260)}"
src=open('shoot.py').read(); sys.argv=['shoot.py','/tmp/c3',P_,C_]; exec(src[:src.index("go('.png')")])
from mathutils.bvhtree import BVHTree
rng=np.random.default_rng(5); PRM=eval(os.environ.get('PRM','{}')); G=lambda k,d:PRM.get(k,d)
e=bpy.data.objects['Body'].evaluated_get(dg); m=e.to_mesh(); bvh=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
E,W=[np.array(R.matrix_world@pb[n].head) for n in('Llo','Lhand')]; Ln=np.linalg.norm(W-E); A=(W-E)/Ln; cp=np.array(co.location); f0=cp-(E+W)/2; f0-=A*(f0@A); f0/=np.linalg.norm(f0); up=np.cross(A,f0); up*=1 if (np.array(co.matrix_world.to_3x3()@Vector((0,1,0)))@up)>0 else -1       # f0 faces the lens, up is up in the picture
NS,NT=520,512; S_=np.linspace(-.10,1.12,NS); T_=np.linspace(-np.pi,np.pi,NT,endpoint=False); dirv=lambda t:np.cos(t)[...,None]*f0+np.sin(t)[...,None]*up
Rb=np.full((62,64),np.nan)
for i,s in enumerate(np.linspace(-.10,1.12,62)):
    for j,t in enumerate(np.linspace(-np.pi,np.pi,64,endpoint=False)):
        h=bvh.ray_cast(Vector(E+A*Ln*s),Vector(np.cos(t)*f0+np.sin(t)*up),.12)
        if h[0] is not None: Rb[i,j]=h[3]
md=np.nanmedian(Rb[20:50],0); print('radius by s',np.round(np.nanmean(Rb,1)[::6]*1000,1),'Ln',Ln)
for i in range(62): q=np.isnan(Rb[i])|(Rb[i]>1.9*np.nanmedian(Rb[22])); Rb[i,q]=np.nanmedian(Rb[22:26],0)[q]
import cv2; from scipy.interpolate import PchipInterpolator as PCH; Rb=np.tile(Rb,(1,3)).astype(np.float32); Rb=cv2.GaussianBlur(Rb,(0,0),1.6)[:,64:128]; Rb=np.c_[Rb,Rb[:,:1]]; mx=np.repeat(np.linspace(0,64,NT,endpoint=False)[None],NS,0).astype(np.float32); my=np.repeat(np.linspace(0,61,NS)[:,None],NT,1).astype(np.float32); Rb=cv2.remap(Rb,mx,my,1)
cap_=cv2.GaussianBlur(np.interp(S_,[-.1,.0,.15,.3,.5,.7,.9,1.12],[.034,.036,.0375,.036,.0315,.0265,.0225,.019]).astype(np.float32)[:,None],(1,0),0) if 0 else PCH([-.1,.0,.15,.3,.5,.7,.9,1.12],[.034,.036,.0375,.036,.0315,.0265,.0225,.019])(S_)[:,None]*1.06; cap_=cap_*(1+np.clip(np.sin(T_),0,1)[None]*np.interp(S_,[-.1,.12,.42],[.55,.42,.06])[:,None]); w8=1/(1+np.exp((Rb-cap_)/.0022)); Rb=Rb*w8+cap_*(1-w8); Rb=cv2.GaussianBlur(np.tile(Rb,(1,3)).astype(np.float32),(0,0),sigmaX=9,sigmaY=12)[:,NT:2*NT]
Rb=Rb*(1+G('TOP',.24)*np.clip(np.sin(T_),0,1)[None]**1.5*np.interp(S_,[-.1,.14,.34],[1,1,0])[:,None])
SS,TT=np.meshgrid(S_,T_,indexing='ij')
from scipy.interpolate import PchipInterpolator as PI
K=G('K',(.27,.64)); TIL=G('TIL',(.050,.045)); wv=lambda k,t:K[k]+TIL[k]*np.sin(t)+.012*np.cos(t)
# bulge: round and fat between the turns, choked under them
d1,d2=SS-wv(0,TT),SS-wv(1,TT); hw=G('HW',.036); km=G('SW',.38)
def dome(x): return np.sqrt(np.clip(1-x**2,0,1))
PN=G('PN',-.16); a1,a2=d1-hw,-d2-hw; mid=(a1>0)&(a2>0); xm=np.where(mid,a1/(a1+a2+1e-9)*2-1,1); B=np.full(SS.shape,PN); hump=lambda x:np.clip(1-np.abs(x)**2.4,0,1)**.5; B=np.where(mid,PN+(km-PN)*hump(xm),B)
xe=np.clip((-d1-hw)/.34,0,1); B=np.where(-d1>hw,PN+(G('SE',.13)-PN)*hump(np.clip((xe-.40)/.40,-1,0))*1.,B); B=np.where((-d1>hw)&(xe>.40),G('SE',.13)*(1-(np.clip((xe-.4)/.6,0,1))**2),B)
xw=np.clip((d2-hw)/.40,0,1); B=np.where(d2>hw,PN+(G('SR',.32)-PN)*hump(np.clip((xw-.36)/.36,-1,0)),B); B=np.where((d2>hw)&(xw>.36),G('SR',.27)*np.cos(np.pi/2*np.clip((xw-.36)/.64,0,1))**1.3,B)
B=cv2.GaussianBlur(B.astype(np.float32),(0,0),3.0)
# separate muscles: each one its own rounded strand, twisting a little on the way to the wrist
MU=G('MU',[(-150,34),(-96,26),(-47,27),(6,30),(58,27),(112,29),(172,24)]); dg_=np.degrees(TT); tw=lambda s,c:c+16*(s-.4)-5*np.sin(3.1*s+c)
lob=np.full(SS.shape,-9.); own=np.zeros(SS.shape,int); lv=np.zeros(SS.shape)
for k,(c,wd) in enumerate(MU):
    x=(dg_-tw(SS,c)+180)%360-180; x=x/(wd*1.0); h=1-x**2; q=h>lob; lob=np.where(q,h,lob); own=np.where(q,k,own); lv=np.where(q,x,lv)
rel=np.sqrt(np.clip(lob,.0,1)); swell=np.clip(.75+B*1.9,.35,1.4)*np.clip((1.06-SS)/.35,.12,1); RR=Rb*(1+B)*(1.03-.40*(1-rel)*swell)
fn=np.tile(rng.standard_normal((NS//70,NT)),(1,3)); fn=cv2.resize(fn.astype(np.float32),(NT*3,NS),interpolation=cv2.INTER_CUBIC); fn=cv2.GaussianBlur(fn,(0,0),1.6)[:,NT:2*NT]; fn/=fn.std(); RR=RR*(1+G('FB',.004)*fn)                                           # fibres, faintly in relief
endf=np.clip((S_+.10)/.12,0,1)*np.clip((1.12-S_)/.14,0,1); RR=RR*(endf[:,None]*.06+.94)
SO=SS-np.where(mid,.012*np.sign(-xm)*np.abs(xm)**6,0)*0
UA=np.array(R.matrix_world@pb['Lup'].head)-E; UA/=np.linalg.norm(UA); sb=G('SB',.17); CEN=E+A*(Ln*S_)[:,None]; i0=int((sb+.10)/1.22*(NS-1))      # past the elbow the muscles turn and follow the upper arm
for i in range(i0-1,-1,-1): q_=G('BEND',.8)*np.clip((sb-S_[i])/.20,0,1)**1.2; d_=-A*(1-q_)+UA*q_; CEN[i]=CEN[i+1]+d_/np.linalg.norm(d_)*Ln*(S_[1]-S_[0])
V=CEN[:,None,:]+dirv(TT)*RR[...,None]
def mesh(n,V,F,smooth=True): me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).reshape(-1,3).tolist(),[],[list(map(int,f)) for f in F]); me.update(); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
idx=np.arange(NS*NT).reshape(NS,NT); F=np.stack([idx[:-1],np.roll(idx,-1,1)[:-1],np.roll(idx,-1,1)[1:],idx[1:]],-1).reshape(-1,4); arm=mesh('arm3',V,F)
at=arm.data.attributes.new('uvm','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[(SS.ravel()+.2)/1.5,(TT.ravel()/np.pi+1)/2,np.clip(lob.ravel(),0,1),np.ones(SS.size)].astype(np.float32).ravel()); at=arm.data.attributes.new('own','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[(own.ravel()+1)/16,(lv.ravel()+1.5)/3,np.clip(np.minimum(np.abs(d1),np.abs(d2)).ravel()/.2,0,1),np.ones(SS.size)].astype(np.float32).ravel())
# chain
wrd=G('WIRE',.0036); parts=[arm]
def surf(k,t,add): s=wv(k,t); i=np.clip((s+.10)/1.22*(NS-1),0,NS-1); j=((t+np.pi)/(2*np.pi)*NT)%NT; r=cv2.remap(Rsm,np.float32([[j]]),np.float32([[i]]),1)[0,0]; return E+A*Ln*s+(np.cos(t)*f0+np.sin(t)*up)*(r+add)
Rsm=cv2.GaussianBlur(np.tile(RR,(1,3)).astype(np.float32),(0,0),sigmaX=14,sigmaY=3)[:,NT:2*NT]
def tube(P,r,n=14,closed=True):
    P=np.asarray(P); T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; return P,T
def linkmesh(c,t,n,b,L,Wd,r,name):                                              # c centre, t along, n plane normal, b=across
    q=[]; h=L/2-Wd/2; a=np.linspace(-np.pi/2,np.pi/2,15)
    for x in np.linspace(-h,h,7)[1:-1]: q.append((x,-Wd/2,0,-1))
    for x in a: q.append((h+Wd/2*np.cos(x),Wd/2*np.sin(x),np.cos(x),np.sin(x)))
    for x in np.linspace(h,-h,6)[1:-1]: q.append((x,Wd/2,0,1))
    for x in a: q.append((-h-Wd/2*np.cos(x),-Wd/2*np.sin(x)*-1 if 0 else Wd/2*np.sin(np.pi/2-(x+np.pi/2)),-np.cos(x),np.sin(-x)))
    V=[];m_=18
    for x,y,nx_,ny_ in q:
        for k in range(m_): g=2*np.pi*k/m_; V.append(c+t*(x+nx_*r*np.cos(g))+b*(y+ny_*r*np.cos(g))+n*(r*np.sin(g)))
    N=len(q); F=[(i*m_+k,((i+1)%N)*m_+k,((i+1)%N)*m_+(k+1)%m_,i*m_+(k+1)%m_) for i in range(N) for k in range(m_)]; o=mesh(name,V,F); parts.append(o); return o
for k in(0,1):
    tt=np.linspace(-np.pi,np.pi,721); pth=np.array([surf(k,t,wrd*.75) for t in tt]); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pth,axis=0),axis=1))]; C0=sl[-1]; pit=G('PITCH',.0190); n=2*max(3,int(round(C0/pit/2))); pit=C0/n; L=pit+wrd*2.15; Wd=G('WID',.0128); print('loop',k,'length mm',C0*1000,'links',n)
    for i in range(n):
        u=(i+.5*(k%2)+G('PH',.25))*pit%C0; t=np.interp(u,sl,tt); c=surf(k,t,wrd*.75); a_=surf(k,t+.05,wrd*.75)-surf(k,t-.05,wrd*.75); a_/=np.linalg.norm(a_); o_=np.cos(t)*f0+np.sin(t)*up; o_=o_-a_*(o_@a_); o_/=np.linalg.norm(o_); b_=np.cross(a_,o_); an=math.radians((38 if i%2 else -50)+rng.uniform(-5,5)); nn=o_*math.cos(an)+b_*math.sin(an); bb=np.cross(nn,a_); linkmesh(c+o_*(.0006 if i%2 else -.0004),a_,nn,bb,L,Wd,wrd,'link%d_%d'%(k,i))
# lock
lk=G('LK',1); tl=math.radians(G('LT',4)); c=surf(lk,tl,0); ay=surf(lk,tl+.12,0)-surf(lk,tl-.12,0); ay/=np.linalg.norm(ay); oz=np.cos(tl)*f0+np.sin(tl)*up; oz=oz-ay*(oz@ay); oz/=np.linalg.norm(oz); tip=math.radians(G('TIP',10)); ay,oz=ay*math.cos(tip)+oz*math.sin(tip),oz*math.cos(tip)-ay*math.sin(tip); ax_=np.cross(ay,oz); LS=G('LS',.94); bw,bh,bt=.043*LS,.037*LS,.0165*LS; o0=c+oz*(bt/2+.0092)-ay*(.021*LS)
def box(name,cx,cy,cz,w,h,t,bev,seg=5):
    V=[o0+ax_*(cx+sx*w/2)+ay*(cy+sy*h/2)+oz*(cz+sz*t/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=mesh(name,V,F,False); o.modifiers.new('b','BEVEL').width=bev; o.modifiers['b'].segments=seg; o.modifiers['b'].limit_method='NONE'; parts.append(o); return o
box('lockbody',0,0,0,bw,bh,bt,.0042*LS); box('lockband',0,-bh*.5+.0052*LS,0,bw+.0006,.0062*LS,bt+.0006,.0016)
def disc(name,cx,cy,z0,r,h,sq=1.,n=40):
    a=np.linspace(0,2*np.pi,n,endpoint=False); V=[o0+ax_*(cx+r*np.cos(q))+ay*(cy+r*sq*np.sin(q))+oz*(bt/2+z) for z in(-.001,z0+h) for q in a]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]; o=mesh(name,V,F,False); o.modifiers.new('b','BEVEL').width=.0005; parts.append(o); return o
disc('lockplate',0,.002*LS,.0010,.0092*LS,.0004,1.12); disc('keyA',0,.0045*LS,.0018,.0033*LS,.0003)
V=[o0+ax_*(x*LS)+ay*(y*LS)+oz*(bt/2+z) for z in(-.001,.0021) for x,y in((-.0013,.003),(.0013,.003),(.0027,-.0052),(-.0027,-.0052))]; parts.append(mesh('keyB',V,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],False))
sr,sw=.0128*LS,.0040*LS; a=np.linspace(0,np.pi,26); Q=[(-sr,y) for y in np.linspace(bh*.45,bh*.5+.009*LS,5)[:-1]]+[(-sr*np.cos(q),bh*.5+.009*LS+sr*np.sin(q)) for q in a]+[(sr,y) for y in np.linspace(bh*.5+.009*LS,bh*.45,5)[1:]]; Q=np.array(Q); Tq=np.gradient(Q,axis=0); Tq/=np.linalg.norm(Tq,axis=1)[:,None]; V=[]
for (x,y),(tx,ty) in zip(Q,Tq):
    for k in range(18): g=2*np.pi*k/18; V.append(o0+ax_*(x-ty*sw*np.cos(g))+ay*(y+tx*sw*np.cos(g))+oz*(sw*np.sin(g)))
n=len(Q); parts.append(mesh('shackle',V,[(i*18+k,(i+1)*18+k,(i+1)*18+(k+1)%18,i*18+(k+1)%18) for i in range(n-1) for k in range(18)]))
# passes
for o in list(sc.objects):
    if o.type=='MESH' and o not in parts: o.hide_render=True
    if o.type=='LIGHT': o.hide_render=True
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=2240,1260,200; r.use_border=True; r.use_crop_to_border=True; X0,Y0,X1,Y1=520,400,1420,1120; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=X0/2240,X1/2240,1-Y1/1260,1-Y0/1260; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; sc.cycles.use_denoising=False
def emi(n,attr=None,c=None,geo=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); em=t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0],o.inputs[0])
    if attr: a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr; t.links.new(a.outputs['Color'],em.inputs[0])
    if c is not None: em.inputs[0].default_value=(*c,1)
    if geo=='n': g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],em.inputs[0])
    if geo=='z': g=t.nodes.new('ShaderNodeCameraData'); a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=1.; t.links.new(g.outputs['View Distance'],a.inputs[0]); t.links.new(a.outputs[0],em.inputs[0])
    return m
def use(fn): [ (o.data.materials.clear(),o.data.materials.append(fn(i,o))) for i,o in enumerate(parts)]
def shot_(n,spp,fw=1.): sc.cycles.samples=spp; sc.cycles.filter_width=fw; r.filepath=OUTP+n; bpy.ops.render.render(write_still=True)
sc.view_settings.view_transform='Raw'; bgk=sc.world.node_tree.nodes['Background']; bgk.inputs[0].default_value=(0,0,0,1); sc.cycles.max_bounces=0
use(lambda i,o:emi('i%d'%i,c=((i+1)/200,0,0))); shot_('_id.png',1,.01); mu,mo=emi('u',attr='uvm'),emi('o',attr='own'); bl=emi('k',c=(0,0,0)); use(lambda i,o:mu if i==0 else bl); shot_('_uv.png',1,.01); use(lambda i,o:mo if i==0 else bl); shot_('_own.png',1,.01); mz=emi('z',geo='z'); use(lambda i,o:mz); shot_('_z.png',1,.01); mn=emi('n',geo='n'); use(lambda i,o:mn); shot_('_n.png',4)
dif=bpy.data.materials.new('d'); dif.use_nodes=True; dif.node_tree.nodes.clear(); a=dif.node_tree.nodes.new('ShaderNodeOutputMaterial'); b=dif.node_tree.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.8,.8,.8,1); dif.node_tree.links.new(b.outputs[0],a.inputs[0]); use(lambda i,o:dif)
lg=bpy.data.lights.new('k','SUN'); lg.energy=3.; lg.angle=.12; lo=bpy.data.objects.new('k',lg); lo.rotation_euler=(co.matrix_world.to_3x3()@Vector(G('SUN',(-.42,.80,.52)))).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(lo); bgk.inputs[0].default_value=(1,1,1,1); bgk.inputs[1].default_value=.38; sc.cycles.max_bounces=2; shot_('_l.png',48)
cam3=np.array(co.matrix_world.to_3x3()); import json; json.dump({'n':[o.name for o in parts],'box':[X0,Y0,X1,Y1],'cam':cam3.tolist()},open(OUTP+'.json','w')); print('done')
