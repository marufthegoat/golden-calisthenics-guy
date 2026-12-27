# real 3D: swollen forearm muscles, chain links that go round it, a lock. Same pose and camera as the punch thumbnail.  python3 chain3d.py outprefix
import sys,os; OUTP=os.path.abspath(sys.argv[1])
P_=os.environ['POSE_']; C_=os.environ['CAM_']
src=open('shoot.py').read(); os.environ.pop('CUTARM',None); sys.argv=['shoot.py','/tmp/c3',P_,C_]; exec(src[:src.index("go('.png')")])
from mathutils.bvhtree import BVHTree
rng=np.random.default_rng(5); PRM=eval(os.environ.get('PRM','{}')); G=lambda k,d:PRM.get(k,d)
e=bpy.data.objects['Body'].evaluated_get(dg); m=e.to_mesh(); bvh=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
E,W=[np.array(R.matrix_world@pb[n].head) for n in('Llo','Lhand')]; Ln=np.linalg.norm(W-E); A=(W-E)/Ln; cp=np.array(co.location); f0=cp-(E+W)/2; f0-=A*(f0@A); f0/=np.linalg.norm(f0); up=np.cross(A,f0); up*=1 if (np.array(co.matrix_world.to_3x3()@Vector((0,1,0)))@up)>0 else -1       # f0 faces the lens, up is up in the picture
NS,NT=900,800; S0,S1=G('SPAN',(-.26,1.10)); S_=np.linspace(S0,S1,NS); T_=np.linspace(-np.pi,np.pi,NT,endpoint=False); dirv=lambda t:np.cos(t)[...,None]*f0+np.sin(t)[...,None]*up
UA=np.array(R.matrix_world@pb['Lup'].head)-E; UA/=np.linalg.norm(UA); HA=np.array(R.matrix_world@pb['Lmiddle1'].head)-W; HA/=np.linalg.norm(HA); sb=G('SB',.14); CEN=E+A*(Ln*S_)[:,None]; ds=Ln*(S_[1]-S_[0]); i0=int((sb-S0)/(S1-S0)*(NS-1))      # the middle line: along the forearm, then bending with the upper arm
for i in range(i0-1,-1,-1): q_=G('BEND',.85)*np.clip((sb-S_[i])/.22,0,1)**1.1; d_=-A*(1-q_)+UA*q_; CEN[i]=CEN[i+1]+d_/np.linalg.norm(d_)*ds
i1=int((.93-S0)/(S1-S0)*(NS-1))
for i in range(i1,NS): q_=np.clip((S_[i]-.93)/.15,0,1)*.8; d_=A*(1-q_)+HA*q_; CEN[i]=CEN[i-1]+d_/np.linalg.norm(d_)*ds
NR=80; Rb=np.full((NR,64),np.nan); si_=np.linspace(0,NS-1,NR).astype(int)
for i in range(NR):
    for j,t in enumerate(np.linspace(-np.pi,np.pi,64,endpoint=False)):
        h=bvh.ray_cast(Vector(CEN[si_[i]]),Vector(np.cos(t)*f0+np.sin(t)*up),.12)
        if h[0] is not None: Rb[i,j]=h[3]
print('radius mm',np.round(np.nanmean(Rb,1)[::8]*1000,1),'Ln',Ln)
for i in range(NR): q=np.isnan(Rb[i]); Rb[i,q]=np.nanmedian(Rb[i])
import cv2; from scipy.interpolate import PchipInterpolator as PCH; Rb=np.tile(Rb,(1,3)).astype(np.float32); Rb=cv2.GaussianBlur(Rb,(0,0),1.1)[:,64:128]; Rb=np.c_[Rb,Rb[:,:1]]; mx=np.repeat(np.linspace(0,64,NT,endpoint=False)[None],NS,0).astype(np.float32); my=np.repeat(np.linspace(0,NR-1,NS)[:,None],NT,1).astype(np.float32); Rb=cv2.remap(Rb,mx,my,1)
Rskin=Rb.copy(); lim_=np.interp(S_,[-.26,.05,.25,.5,.8,1.1],G('LIM',[.050,.044,.040,.034,.027,.024]))[:,None]; Rb=np.minimum(Rb,lim_*1.25); Rb=cv2.GaussianBlur(np.tile(Rb,(1,3)).astype(np.float32),(0,0),sigmaX=10,sigmaY=8)[:,NT:2*NT]
SS,TT=np.meshgrid(S_,T_,indexing='ij')
from scipy.interpolate import PchipInterpolator as PI
K=G('K',(.33,.775)); TIL=G('TIL',(.050,.045)); wv=lambda k,t:K[k]+TIL[k]*np.sin(t)+.012*np.cos(t)
# bulge: round and fat between the turns, choked under them
d1,d2=SS-wv(0,TT),SS-wv(1,TT); hw=G('HW',.036); km=G('SW',.58)
def dome(x): return np.sqrt(np.clip(1-x**2,0,1))
PN=G('PN',-.16); a1,a2=d1-hw,-d2-hw; mid=(a1>0)&(a2>0); xm=np.where(mid,a1/(a1+a2+1e-9)*2-1,1); B=np.full(SS.shape,PN); hump=lambda x:np.clip(1-np.abs(x)**2.4,0,1)**.5; B=np.where(mid,PN+(km-PN)*hump(xm),B)
xe=np.clip((-d1-hw)/G('LE',.19),0,1); B=np.where(-d1>hw,PN+(G('SE',.11)-PN)*hump(np.clip((xe-.40)/.40,-1,0))*1.,B); B=np.where((-d1>hw)&(xe>.40),G('SE',.09)*(1-(np.clip((xe-.4)/.6,0,1))**2),B)
xw=np.clip((d2-hw)/G('LW',.14),0,1); B=np.where(d2>hw,PN+(G('SR',.14)-PN)*hump(np.clip((xw-.36)/.36,-1,0)),B); B=np.where((d2>hw)&(xw>.36),G('SR',.11)*np.cos(np.pi/2*np.clip((xw-.36)/.64,0,1))**1.3,B)
B=cv2.GaussianBlur(B.astype(np.float32),(0,0),3.0)
# separate muscles: each one its own rounded strand, twisting a little on the way to the wrist
MU=G('MU',[(-92,45),(-2,46),(88,45),(178,45)]); dg_=np.degrees(TT); tw=lambda s,c:c+G('TWI',14)*(s-.4)
lob=np.full(SS.shape,-9.); own=np.zeros(SS.shape,int); lv=np.zeros(SS.shape)
for k,(c,wd) in enumerate(MU):
    x=(dg_-tw(SS,c)+180)%360-180; x=x/(wd*1.0); h=1-x**2; q=h>lob; lob=np.where(q,h,lob); own=np.where(q,k,own); lv=np.where(q,x,lv)
rel=np.sqrt(np.clip(lob,.0,1)); swell=np.clip(.80+B*1.7,.40,1.4); ek=np.array(G('EK',[.055,.05,.11,.06,.06]))[own]; wk=np.array(G('WK',[.90,.905,.90,.90,.90]))[own]; ax1=np.clip(np.abs(lv),0,1); se=ek+G('TE',.10)*ax1**2.4; tg=(TT-G('TGC',.02)+np.pi)%(2*np.pi)-np.pi; sw=G('TG0',.895)+G('TG1',.185)*np.exp(-(tg/G('TGW',.66))**2); de=SS-se; dw=sw-SS; keep=(de>0)&(dw>0); rnd=np.clip(np.minimum(de/.09,dw/.12),0,1); rnd=np.sqrt(np.clip(1-(1-rnd)**2,0,1))      # every muscle is a closed shape: it swells, tapers and stops at its own rounded point
wskin=np.clip(np.maximum((.34-SS)/.13,(SS-.80)/.06),0,1); wskin=wskin**2*(3-2*wskin); base=np.where(wskin>0,Rskin*wskin+Rb*(1-wskin),Rb); body_=base*(1+B)*(1.03-G('CREV',.27)*(1-rel)*swell); over=Rskin+.0036+(G('THK',.0060)+G('EB',.0045)*np.clip((.45-SS)/.1,0,1))*rel*rnd; RR=body_*(1-wskin)+np.maximum(over,0)*wskin
RR=cv2.GaussianBlur(RR.astype(np.float32),(0,0),sigmaX=1.2,sigmaY=9)
fn=np.tile(rng.standard_normal((NS//70,NT)),(1,3)); fn=cv2.resize(fn.astype(np.float32),(NT*3,NS),interpolation=cv2.INTER_CUBIC); fn=cv2.GaussianBlur(fn,(0,0),1.6)[:,NT:2*NT]; fn/=fn.std(); RR=RR*(1+G('FB',.003)*fn)
V=CEN[:,None,:]+dirv(TT)*RR[...,None]
def mesh(n,V,F,smooth=True): me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).reshape(-1,3).tolist(),[],[list(map(int,f)) for f in F]); me.update(); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
idx=np.arange(NS*NT).reshape(NS,NT); F=np.stack([idx[:-1],np.roll(idx,-1,1)[:-1],np.roll(idx,-1,1)[1:],idx[1:]],-1).reshape(-1,4); kf_=(keep[:-1]&keep[1:]&np.roll(keep,-1,1)[:-1]&np.roll(keep,-1,1)[1:]).ravel(); F=F[kf_]; arm=mesh('arm3',V,F)
at=arm.data.attributes.new('uvm','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[(SS.ravel()+.4)/1.6,(TT.ravel()/np.pi+1)/2,np.clip(lob.ravel(),0,1),np.ones(SS.size)].astype(np.float32).ravel()); at=arm.data.attributes.new('own','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[(own.ravel()+1)/16,(lv.ravel()+1.5)/3,np.clip(dw.ravel()/.2,0,1),np.ones(SS.size)].astype(np.float32).ravel())
# chain
wrd=G('WIRE',.0042); parts=[arm]
def surf(k,t,add): s=wv(k,t); i=np.clip((s-S0)/(S1-S0)*(NS-1),0,NS-1); j=((t+np.pi)/(2*np.pi)*NT)%NT; r=cv2.remap(Rsm,np.float32([[j]]),np.float32([[i]]),1)[0,0]; return CEN[int(i)]+A*Ln*(s-S_[int(i)])+(np.cos(t)*f0+np.sin(t)*up)*(r+add)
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
    tt=np.linspace(-np.pi,np.pi,721); pth=np.array([surf(k,t,wrd*.75) for t in tt]); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pth,axis=0),axis=1))]; C0=sl[-1]; pit=G('PITCH',.0215); n=2*max(3,int(round(C0/pit/2))); pit=C0/n; L=pit+wrd*2.15; Wd=G('WID',.0148); print('loop',k,'length mm',C0*1000,'links',n)
    for i in range(n):
        u=(i+.5*(k%2)+G('PH',.25))*pit%C0; t=np.interp(u,sl,tt); c=surf(k,t,wrd*.75); a_=surf(k,t+.05,wrd*.75)-surf(k,t-.05,wrd*.75); a_/=np.linalg.norm(a_); o_=np.cos(t)*f0+np.sin(t)*up; o_=o_-a_*(o_@a_); o_/=np.linalg.norm(o_); b_=np.cross(a_,o_); an=math.radians((38 if i%2 else -50)+rng.uniform(-5,5)); nn=o_*math.cos(an)+b_*math.sin(an); bb=np.cross(nn,a_); linkmesh(c+o_*(.0006 if i%2 else -.0004),a_,nn,bb,L,Wd,wrd,'link%d_%d'%(k,i))
# lock
lk=G('LK',1); tl=math.radians(G('LT',2)); c=surf(lk,tl,0); ay=surf(lk,tl+.12,0)-surf(lk,tl-.12,0); ay/=np.linalg.norm(ay); oz=np.cos(tl)*f0+np.sin(tl)*up; oz=oz-ay*(oz@ay); oz/=np.linalg.norm(oz); tip=math.radians(G('TIP',4)); ay,oz=ay*math.cos(tip)+oz*math.sin(tip),oz*math.cos(tip)-ay*math.sin(tip); ax_=np.cross(ay,oz); LS=G('LS',1.04); bw,bh,bt=.043*LS,.037*LS,.0165*LS; o0=c+oz*(bt/2+G('LO',.0150))-ay*(.021*LS)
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
exec(open('cutarm.py').read()); cutarm(*G('CUT',(.17,.86))); BODY=[bpy.data.objects[n] for n in('Body','Shorts','Hair','Eyes')]
for o in list(sc.objects):
    if o.type=='MESH' and o not in parts and o not in BODY: o.hide_render=True
    if o.type=='LIGHT': o.hide_render=True
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=2240,1260,200; r.use_border=True; r.use_crop_to_border=True; X0,Y0,X1,Y1=G('BOX',(560,480,1340,1080)); r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=X0/2240,X1/2240,1-Y1/1260,1-Y0/1260; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; sc.cycles.use_denoising=False
def emi(n,attr=None,c=None,geo=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); em=t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0],o.inputs[0])
    if attr: a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr; t.links.new(a.outputs['Color'],em.inputs[0])
    if c is not None: em.inputs[0].default_value=(*c,1)
    if geo=='n': g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],em.inputs[0])
    if geo=='z': g=t.nodes.new('ShaderNodeCameraData'); a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=1.; t.links.new(g.outputs['View Distance'],a.inputs[0]); t.links.new(a.outputs[0],em.inputs[0])
    return m
def use(fn): [ (o.data.materials.clear(),o.data.materials.append(fn(i,o))) for i,o in enumerate(parts)]
hold=emi('hold',c=(0,0,0))
def bodymat(m):
    for o in BODY: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
bodymat(hold)
def shot_(n,spp,fw=1.): sc.cycles.samples=spp; sc.cycles.filter_width=fw; r.filepath=OUTP+n; bpy.ops.render.render(write_still=True)
sc.view_settings.view_transform='Raw'; bgk=sc.world.node_tree.nodes['Background']; bgk.inputs[0].default_value=(0,0,0,1); sc.cycles.max_bounces=0
use(lambda i,o:emi('i%d'%i,c=((i+1)/200,0,0))); shot_('_id.png',1,.01); mu,mo=emi('u',attr='uvm'),emi('o',attr='own'); bl=emi('k',c=(0,0,0)); use(lambda i,o:mu if i==0 else bl); shot_('_uv.png',1,.01); use(lambda i,o:mo if i==0 else bl); shot_('_own.png',1,.01); mz=emi('z',geo='z'); use(lambda i,o:mz); shot_('_z.png',1,.01); mn=emi('n',geo='n'); use(lambda i,o:mn); shot_('_n.png',4)
dif=bpy.data.materials.new('d'); dif.use_nodes=True; dif.node_tree.nodes.clear(); a=dif.node_tree.nodes.new('ShaderNodeOutputMaterial'); b=dif.node_tree.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.8,.8,.8,1); dif.node_tree.links.new(b.outputs[0],a.inputs[0]); use(lambda i,o:dif); bodymat(dif)
lg=bpy.data.lights.new('k','SUN'); lg.energy=3.; lg.angle=.12; lo=bpy.data.objects.new('k',lg); lo.rotation_euler=(Matrix.Rotation(math.radians(cam_['az']),3,'Z')@Vector(G('SUN',(-.60,-.56,.62)))).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(lo); bgk.inputs[0].default_value=(1,1,1,1); bgk.inputs[1].default_value=.38; sc.cycles.max_bounces=2; shot_('_l.png',48)
cam3=np.array(co.matrix_world.to_3x3()); import json; json.dump({'n':[o.name for o in parts],'box':[X0,Y0,X1,Y1],'cam':cam3.tolist()},open(OUTP+'.json','w')); print('done')
