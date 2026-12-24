# geometry passes from Blender for one or more frames: python3 render8.py f1 f2 ... -> /tmp/p8_XXX.npz
import sys,os,time; from geo8 import *; from paint8 import paint
import bpy; from mathutils import Vector
CHIN=float(os.environ.get('CHIN','.22'))
def bulge(t):                         # the working forearm swells a little as it contracts
    ef=(curl(t%1)+36)/84; V=r.V.copy()
    for S,sg in(('.L',1),('.R',-1)):
        e,w=r.head['forearm'+S],r.head['hand'+S]; d=w-e; L=np.linalg.norm(d); d=d/L; q=V-e; u=q@d/L; m=(V[:,0]*sg>.12)&(ARM>.5); V+=(q-(q@d)[:,None]*d)*(.075*ef*np.exp(-((u-.30)/.20)**2)*m)[:,None]
    return V
RW,RH=[int(x) for x in os.environ.get('RS','1920,1080').split(',')]; FR=[int(f) for f in sys.argv[1:]]
r=Rig(); r.key(); LAM=r.lab%100; ARM=((np.abs(r.V[:,0])>.188)|(r.canon[:,2]<.5)).astype(float); CN=r.canon.copy(); CN[CN[:,2]<.5]=[9,9,-9]; HV,HF=hair()
def smooth(V,n):
    for _ in range(n): V=.4*V+.6*(r.A@V)
    return V
def nrm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V); [np.add.at(o,F[:,i],n) for i in range(3)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
_s=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); _cz,_cy=r.canon[:,2],r.canon[:,1]                # chin: a little wider and blunter, jaw angle untouched
_q=_s((1.552-_cz)/.042)*_s((-.030-_cy)/.030)*(_cz>1.478)*(r.V[:,2]>1.55); r.V[:,0]*=1+CHIN*_q
_a=smooth(r.V,10); _b=smooth(_a,95); _n=nrm(smooth(_a,35),r.F); _c=((_a-_b)*_n).sum(1); _m=1/(1+np.exp((r.V[:,2]-1.545)/.008))*(r.canon[:,2]>.7)*(~np.isin(r.lab%100,[18,19,20,21,22,23]))
_c=np.where(_c<0,np.clip(_c,-.0042,0)*1.5,np.clip(_c,0,.004)*.7)*_m                 # deeper grooves, fuller bellies; pits are clipped
for _ in range(4): _c=.5*_c+.5*(r.A@_c)
r.V=r.V+_n*_c[:,None]
S1=smooth(r.V,10); S4=smooth(S1,35); S5=smooth(S4,115)
def nrm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V); [np.add.at(o,F[:,i],n) for i in range(3)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
RN=nrm(S4,r.F); CV=((S1-smooth(S4,60))*RN).sum(1)            # relief: + on the belly of a muscle, - in the groove between two
az,el=math.radians(float(os.environ.get('AZ','40'))),math.radians(float(os.environ.get('EL','7'))); CD=np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)]); CT=np.array(eval(os.environ.get('CT','(.03,-.17,1.455)'))); DI=float(os.environ.get('DI','1.75')); LENS=float(os.environ.get('LENS','50'))
rt=np.array([math.cos(az),math.sin(az),0]); up=np.cross(CD,rt); up=-up if up[2]<0 else up; LT=CD*.17-rt*.66+up*.73; LT/=np.linalg.norm(LT)
def rbox(x0,x1,y0,y1,z0,z1,b=.02):
    V=[];F=[]; q=[(y0+b,z1),(y1,z1),(y1,z0),(y0,z0),(y0,z1-b)]; n=len(q); V=[[x0,a,c] for a,c in q]+[[x1,a,c] for a,c in q]
    for i in range(n): j=(i+1)%n; F+=[[i,j,n+j],[i,n+j,n+i]]
    for i in range(1,n-1): F+=[[0,i+1,i],[n,n+i,n+i+1]]
    return np.array(V,float),np.array(F)
def dumbbell(D,S):
    M=r.rest['M'+S]; w=r.head['hand'+S]; R,t=D['hand'+S][:3,:3],D['hand'+S][:3,3]; q=lambda p:((np.asarray(p)*HS)@M.T+w)@R.T+t; B=H8['BC'];u=H8['BU'];rb=float(H8['RB'])*HS
    parts=[(cyl(q(B-.066*u),q(B+.066*u),rb,40),4)]
    for k in(-1,1):
        for a,b,rr in((.062,.068,.032),(.068,.104,.047),(.104,.111,.040)): parts.append((cyl(q(B+k*a*u),q(B+k*b*u),rr,8 if rr>.04 else 24),3))
        parts.append((cyl(q(B+k*.111*u),q(B+k*.117*u),.017,24),4))
    return parts
H8=np.load('hand8.npz')
def mesh(name,V,F,pa,pb,pc=None,pr=None):
    if name in bpy.data.objects: o=bpy.data.objects[name]; m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    m=bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.astype(np.float32).ravel()); m.loops.add(len(F)*3); m.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32)); m.update(calc_edges=True)
    for n,p in(('pa',pa),('pb',pb),('pc',pc),('pr',pr)):
        if p is None: continue
        a=m.attributes.new(n,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(p,np.float32).ravel())
    m.materials.append(None); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); return o
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type!='ARMATURE': o.hide_render=True
def emit(k):
    m=bpy.data.materials.new('E'+k); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=k; nt.links.new(a.outputs['Vector'],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); return m
MT={k:emit(k) for k in('pa','pb','pc','pr')}; dm=bpy.data.materials.new('dif'); dm.use_nodes=True; dm.node_tree.nodes.clear(); d_=dm.node_tree.nodes.new('ShaderNodeBsdfDiffuse'); o_=dm.node_tree.nodes.new('ShaderNodeOutputMaterial'); d_.inputs[0].default_value=(1,1,1,1); dm.node_tree.links.new(d_.outputs[0],o_.inputs[0]); MT['cs']=dm
su=bpy.data.lights.new('sun','SUN'); su.angle=0; su.energy=math.pi; so=bpy.data.objects.new('sun',su); sc.collection.objects.link(so); so.rotation_euler=(-Vector(LT)).to_track_quat('-Z','Y').to_euler(); w=bpy.data.worlds.new('w0'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=LENS; cd.sensor_width=36; cd.clip_start=.01; cam.location=Vector(CT+CD*DI); cam.rotation_euler=(-Vector(CD)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=1; cy.max_bounces=0; cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.pixel_filter_type='BOX'; cy.filter_width=.01; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; IS=sc.render.image_settings; IS.file_format='OPEN_EXR'; IS.color_mode='RGBA'; IS.color_depth='32'; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=RW,RH,100
C=CT+CD*DI; dep=lambda V:-(C-V)@CD*-1
D0=r.mats(1); e_=D0['forearm.L'][:3,:3]@r.head['forearm.L']+D0['forearm.L'][:3,3]; w_=D0['hand.L'][:3,:3]@r.head['hand.L']+D0['hand.L'][:3,3]; V0=r.skin(D0); near=(np.abs(V0[:,1]-(e_[1]*.45+w_[1]*.55))<.05)&(V0[:,0]>.1); ztop=V0[near,2].min()+.012; print('bench top',ztop,'elbow',e_.round(3),'wrist',w_.round(3))
BX=rbox(-.40,.40,w_[1]+.045,e_[1]+.10,ztop-.085,ztop); BX2=rbox(-.33,.33,w_[1]+.10,e_[1]+.04,.55,ztop-.085,.001)
for f in FR:
    t0=time.time(); D=r.mats(f); V=r.skin(D,bulge((f-1)/N)); n4=nrm(r.skin(D,S4),r.F); n1=nrm(r.skin(D,S1),r.F); nl=n4@LT; n=len(V); O=[]
    O.append(mesh('B',V,r.F,np.stack([np.full(n,1.),ARM,dep(V)],1),np.stack([nl,n1@LT,CV],1),CN,r.V))
    h=HV@D['head'][:3,:3].T+D['head'][:3,3]; O.append(mesh('H',h,HF,np.stack([np.full(len(h),2.),h*0+0][:1]+[np.zeros(len(h)),dep(h)],1),np.stack([nrm(h,HF)@LT,np.full(len(h),-.05),np.full(len(h),-.05)],1),np.tile([9.,9,-9],(len(h),1)),HV))
    k=0
    sh_,sf_=shorts(); sp=D['spine']; sh_=sh_@sp[:3,:3].T+sp[:3,3]; ex=[((sh_,sf_),7)]+[p for S in('.L','.R') for p in dumbbell(D,S)]+[(BX,5),(BX2,6)]
    for (v,g),i in ex:
        g=g.copy(); ce=v.mean(0); fl_=((np.cross(v[g[:,1]]-v[g[:,0]],v[g[:,2]]-v[g[:,0]])*(v[g].mean(1)-ce)).sum(1)<0); g[fl_]=g[fl_][:,::-1]
        v2=v[g].reshape(-1,3); g2=np.arange(len(v2)).reshape(-1,3); fn=np.cross(v[g[:,1]]-v[g[:,0]],v[g[:,2]]-v[g[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fl=np.repeat(fn@LT,3); O.append(mesh('X%d'%k,v2,g2,np.stack([np.full(len(v2),float(i)),np.repeat(np.arange(len(g)),3)*1.,dep(v2)],1),np.stack([fl,np.full(len(v2),-.05),np.full(len(v2),-.05)],1))); k+=1; O[-1].visible_shadow=i not in(3,4)
    out={}
    for p in MT:
        for o in O: o.data.materials[0]=MT[p]
        sc.render.filepath='/tmp/p8_%s.exr'%p; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; a=np.empty(RW*RH*4,np.float32); im.pixels.foreach_get(a); a=np.flipud(a.reshape(RH,RW,4)); out[p]=a[...,:3].copy() if p!='cs' else a[...,0].copy(); out['a']=a[...,3].copy(); bpy.data.images.remove(im)
    hc=D['head']; np.savez('/tmp/p8_%03d.npz'%f,S=LENS/36*RW/DI,geo=np.array([np.concatenate([r.head['forearm'+S],r.head['hand'+S],r.rest['M'+S].ravel(),[sg]]) for S,sg in(('.L',1),('.R',-1))]),**out); print('frame',f,round(time.time()-t0,1),'s')
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=HERE+'/curl8.blend')
