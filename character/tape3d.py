# a sewing tape measure pulled tight round his left forearm, loose end curling up into the free space. Same pose, camera and lens as the punch thumbnail.  python3 tape3d.py outprefix      PRM="{...}" for settings, FAST=1 for a quick look
import sys,os; OUTP=os.path.abspath(sys.argv[1]); PRM=eval(os.environ.get('PRM','{}')); G=lambda k,d:PRM.get(k,d); FAST=bool(os.environ.get('FAST'))
P_="TH5"; C_="{'az':35,'el':0,'pos':(0.12,-0.633,1.192),'look':(-0.055,-0.216,1.418),'lens':14.6,'roll':0,'res':(2240,1260)}"
src=open('shoot.py').read(); sys.argv=['shoot.py','/tmp/tp',P_,C_]; exec(src[:src.index("go('.png')")])
from mathutils.bvhtree import BVHTree; from scipy.spatial import ConvexHull; from scipy.interpolate import CubicSpline as CSP
e=bpy.data.objects['Body'].evaluated_get(dg); m=e.to_mesh(); bvh=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons])
E,W=[np.array(R.matrix_world@pb[n].head) for n in('Llo','Lhand')]; Ln=np.linalg.norm(W-E); A=(W-E)/Ln; cp=np.array(co.location); f0=cp-(E+W)/2; f0-=A*(f0@A); f0/=np.linalg.norm(f0); up=np.cross(A,f0); CM=np.array(co.matrix_world.to_3x3()); up*=1 if CM[:,1]@up>0 else -1
print('A in camera space',np.round(A@CM,2),'forearm mm',round(Ln*1000))
# picture position (1920x1080 of the final thumbnail) <-> space
Z_=1920/1548.
def ray(x,y): X,Y=x/Z_+107,y/Z_+187; d=np.array([(X/2240-.5)*36/14.6,-(Y-630)/2240*36/14.6,-1.]); return CM@d
def pix(p): q=(np.asarray(p)-cp)@CM; return np.stack([((q[...,0]/-q[...,2]*14.6/36+.5)*2240-107)*Z_,((-q[...,1]/-q[...,2]*14.6/36)*2240+630-187)*Z_],-1),-q[...,2]
# taut ring = convex hull of his arm's cross-section, on a slightly slanted plane
s0,WD,OFF=G('S',.42),G('WD',.020),G('OFF',.0068)
CO=np.zeros(3)
for _ in range(3):                                                              # the bone line is far off centre in his forearm: walk to the real middle of the cross-section
    q_=[]
    for a in np.linspace(-np.pi,np.pi,121)[:-1]:
        d=np.cos(a)*f0+np.sin(a)*up; h=bvh.ray_cast(Vector(E+A*Ln*s0+CO+d*.075),Vector(-d),.075)
        if h[0] is not None and h[3]>.001: q_.append(np.array(h[0])-(E+A*Ln*s0))
    q_=np.array(q_); CO=.5*f0*((q_@f0).max()+(q_@f0).min())+.5*up*((q_@up).max()+(q_@up).min()); print('middle of the arm, off the bone line by mm',np.round(CO*1000@np.c_[f0,up],1),'size',np.round(np.ptp(q_@np.c_[f0,up],0)*1000,1))
def hullr(s):
    t=np.linspace(-np.pi,np.pi,181)[:-1]; q=[]
    for a in t:
        d=np.cos(a)*f0+np.sin(a)*up; h=bvh.ray_cast(Vector(E+A*Ln*s+CO+d*.066),Vector(-d),.066); q.append(.066-h[3] if h[0] is not None and h[3]>.001 else np.nan)
    q=np.array(q); md=np.nanmedian(q); q=np.where(np.isnan(q)|(q>1.6*md),md,q); p=np.c_[q*np.cos(t),q*np.sin(t)]; H=p[ConvexHull(p).vertices]; ha=np.arctan2(H[:,1],H[:,0]); o=np.argsort(ha); H=H[o]; ha=ha[o]; H=np.r_[H[-1:],H,H[:1]]; f=np.linspace(-np.pi,np.pi,721); out=np.empty(721)
    for k,a in enumerate(f):
        d=np.array([np.cos(a),np.sin(a)]); i=min(max(np.searchsorted(ha,a),0),len(H)-2); a1,b1=H[i],H[i+1]; M=np.c_[d,-(b1-a1)]; out[k]=np.linalg.solve(M,a1)[0]
    return out
SG=np.linspace(s0-.12,s0+.12,9); HR=np.array([hullr(s) for s in SG]); HR=np.array([HR[max(i-1,0):i+2].max(0) for i in range(9)]); print('girth mm',round(float((HR[4].mean()*2*np.pi)*1000)))
from scipy.interpolate import RegularGridInterpolator as RG; rr_=RG((SG,np.linspace(-np.pi,np.pi,721)),HR,bounds_error=False,fill_value=None); wr=lambda t:(t+np.pi)%(2*np.pi)-np.pi
t0,t1=math.radians(G('T0',4)),math.radians(G('T1',393)); tt=np.linspace(t0,t1,900); turn=(tt-t0)/(2*np.pi)
ax=s0+(OFF/Ln)*(turn-.5)*G('DIR',-1)*2/1.26; lift=.0016+.0013*np.clip((turn-.93)/.07,0,1)
ring=np.array([E+CO+A*Ln*a_+(np.cos(t)*f0+np.sin(t)*up)*(float(rr_((a_,wr(t))))+l_) for a_,t,l_ in zip(ax,tt,lift)])
px,dp=pix(ring[-1]); print('leaves the arm at',px.round(),'depth',round(float(dp),3)); 
KN=G('KN',[(1128,585,0),(1078,470,0),(1000,385,0),(885,330,-.004),(735,280,-.008),(628,185,-.008),(672,82,0),(800,64,.010),(886,140,.016),(836,222,.018),(765,190,.014)])
fr=np.array([cp+ray(x,y)*(dp+d) for x,y,d in KN]); C0=np.vstack([ring[-90::30],ring[-1:],fr]); L0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C0,axis=0),axis=1)**.8)]; cs=CSP(L0,C0,axis=0); free=cs(np.linspace(L0[3],L0[-1],900))[1:]
P=np.vstack([ring,free]); nr=len(ring); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=1400; q=np.linspace(0,l[-1],n); P=np.stack([np.interp(q,l,P[:,k]) for k in range(3)],1); lr=l[nr-1]; print('tape length mm',round(l[-1]*1000),'on the arm',round(lr*1000))
import cv2; sm=lambda a,s_:np.stack([cv2.GaussianBlur(np.r_[2*a[0,k]-a[1:41,k][::-1],a[:,k],2*a[-1,k]-a[-41:-1,k][::-1]].astype(np.float64)[:,None],(1,0),sigmaX=.1,sigmaY=s_)[40:-40,0] for k in range(3)],1)
Ps=sm(P,7); bl=np.clip((q-lr+.004)/.01,0,1)[:,None]; P=P*(1-bl)+Ps*bl
T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; WF=CM@np.array(G('WF',(-.62,.18,.76))); WF/=np.linalg.norm(WF); k_=np.clip((q-lr)/G('TWL',.10),0,1); k_=(k_*k_*(3-2*k_))[:,None]; B=A*(1-k_)+WF*k_; vd=P-cp; vd/=np.linalg.norm(vd,axis=1)[:,None]; ip=np.cross(T,vd); ip/=np.linalg.norm(ip,axis=1)[:,None]; ip*=np.sign((ip[int(n*lr/l[-1])+15]*A).sum()); B=B+ip*k_*G('LAM',.55); B-=T*(B*T).sum(1)[:,None]; B/=np.linalg.norm(B,axis=1)[:,None]; B=sm(B,14); B-=T*(B*T).sum(1)[:,None]; B/=np.linalg.norm(B,axis=1)[:,None]; N=np.cross(T,B)
N*=np.sign((N[:nr//3]*(P[:nr//3]-(E+CO+A*Ln*s0))).sum())
nv=9; vv=np.linspace(-.5,.5,nv); V=P[:,None]+B[:,None]*(vv[None,:,None]*WD); F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(n-1) for j in range(nv-1)]
me=bpy.data.meshes.new('tape'); me.from_pydata(V.reshape(-1,3).tolist(),[],F); me.update(); me.polygons.foreach_set('use_smooth',np.full(len(F),True)); tp=bpy.data.objects.new('tape',me); sc.collection.objects.link(tp)
fn_=np.array(me.polygons[0].normal); 
if fn_@N[0]<0: me.flip_normals()
LEN=l[-1]; at=me.attributes.new('uvt','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.repeat(q/LEN,nv),np.tile(vv+.5,n),np.zeros(n*nv),np.ones(n*nv)].astype(np.float32).ravel())
body=[o for o in sc.objects if o.type=='MESH' and o is not tp]
for o in sc.objects:
    if o.type=='LIGHT': o.hide_render=True
r=sc.render; pc=100 if FAST else 248; r.resolution_x,r.resolution_y,r.resolution_percentage=2240,1260,pc; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=107/2240,1655/2240,1-(187+1548*9/16)/1260,1-187/1260; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; sc.cycles.max_bounces=0; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0,0,0,1)
def nodes(nm): m=bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); return m,t,o
def emi(nm,c=None,kind=None):
    m,t,o=nodes(nm); em=t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0],o.inputs[0])
    if c is not None: em.inputs[0].default_value=(*c,1)
    if kind=='uv': a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='uvt'; g=t.nodes.new('ShaderNodeNewGeometry'); s=t.nodes.new('ShaderNodeSeparateColor'); j=t.nodes.new('ShaderNodeCombineColor'); mm=t.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY_ADD'; mm.inputs[1].default_value=.4; mm.inputs[2].default_value=.5; t.links.new(a.outputs['Color'],s.inputs[0]); t.links.new(s.outputs[0],j.inputs[0]); t.links.new(s.outputs[1],j.inputs[1]); t.links.new(g.outputs['Backfacing'],mm.inputs[0]); t.links.new(mm.outputs[0],j.inputs[2]); t.links.new(j.outputs[0],em.inputs[0])
    if kind=='z': g=t.nodes.new('ShaderNodeCameraData'); t.links.new(g.outputs['View Distance'],em.inputs[0])
    return m
def put(o,m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
def shot_(nm,spp,fw=.01): sc.cycles.samples=spp; sc.cycles.filter_width=fw; r.filepath=OUTP+nm; bpy.ops.render.render(write_still=True)
blk=emi('k',(0,0,0)); [put(o,blk) for o in body]; put(tp,emi('uv',kind='uv')); shot_('_uv.png',1); mz=emi('z',kind='z'); [put(o,mz) for o in body+[tp]]; shot_('_z.png',1)
d,t,o_=nodes('d'); b=t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.8,.8,.8,1); t.links.new(b.outputs[0],o_.inputs[0]); [put(o,d) for o in body+[tp]]
lg=bpy.data.lights.new('k','SUN'); lg.energy=3.; lg.angle=.10; lo=bpy.data.objects.new('k',lg); lo.rotation_euler=Vector(CM@np.array(G('SUN',(-.42,.80,.52)))).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(lo); bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.38; sc.cycles.max_bounces=1; sp=8 if FAST else 40; shot_('_l.png',sp,1.); tp.hide_render=True; shot_('_l0.png',sp,1.)
json.dump({'len':LEN*1000,'ring':lr*1000,'wd':WD*1000},open(OUTP+'.json','w')); print('done')
