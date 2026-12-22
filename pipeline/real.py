# Realistic relight of a saved posed scene. python3 real.py scene.blend out.png [W H samples] ; VEINS from veins.json
import sys,json,math,os,numpy as np,bpy,bmesh,mathutils
from mathutils import Vector
f,out=sys.argv[1:3]; RW,RH,SMP=(list(map(int,sys.argv[3:6]))+[1600,900,48][len(sys.argv[3:6]):])
bpy.ops.wm.open_mainfile(filepath=f); sc=bpy.context.scene; cam=sc.camera
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+0.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))+(1,)
# strip cartoon outline shells
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    for m in list(o.modifiers):
        if m.type=='SOLIDIFY': o.modifiers.remove(m)
    ix=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name.startswith('outline')]
    if ix and len(o.data.polygons):
        mi=np.empty(len(o.data.polygons),int); o.data.polygons.foreach_get('material_index',mi)
        if np.isin(mi,ix).any():
            bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.material_index in ix],context='FACES'); bm.to_mesh(o.data); bm.free()
def mat(name,base,rough,**k):
    m=bpy.data.materials.new('R_'+name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(base); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,nt,b
def noise(nt,scale,detail=4,vec=None):
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    if vec: nt.links.new(vec,n.inputs['Vector'])
    return n
def geo(nt): return nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
def ramp(nt,src,stops):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position,e[0].color=stops[0][0],lin(stops[0][1]); e[1].position,e[1].color=stops[1][0],lin(stops[1][1])
    for p,c in stops[2:]: x=e.new(p); x.color=lin(c)
    nt.links.new(src,r.inputs[0]); return r.outputs[0]
def bump(nt,b,hs):
    prev=None
    for h,st,d in hs:
        q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=d; nt.links.new(h,q.inputs['Height'])
        if prev: nt.links.new(prev,q.inputs['Normal'])
        prev=q.outputs[0]
    nt.links.new(prev,b.inputs['Normal'])
# --- vein + striation height map, projected from the camera
import cv2
VS_=4; hm=np.zeros((540*VS_,960*VS_),np.float32); VJ=json.load(open('veins.json')) if os.path.exists('veins.json') else {}
key=os.path.basename(f).split('.')[0]; rg_=np.random.RandomState(5)
def smoothpath(v,rng):
    P=np.array(v['p'],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(d[-1]/0.5)+8; u=np.linspace(0,d[-1],n)
    Q=np.stack([np.interp(u,d,P[:,i]) for i in (0,1)],1)
    for _ in range(300): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    k=np.hanning(61); k/=np.sqrt((k**2).sum()); w=np.convolve(rng.randn(n+140),k,'same')[70:70+n]*v.get('wob',0.55); fade=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/20.); w*=fade
    T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    return Q+np.stack([-T[:,1],T[:,0]],1)*w[:,None],np.linspace(0,1,n)
for v in VJ.get(key,[]):
    if v.get('m','skin')!='skin': continue
    Q,tt=smoothpath(v,rg_); one=np.zeros_like(hm)
    for i in range(0,len(Q)-1):
        r=v['r']*(1-0.45*tt[i])*VS_; e=min(1,tt[i]/0.08+0.25*(v.get('br',0)),(1-tt[i])/0.18)
        cv2.circle(one,(int(Q[i,0]*VS_*8),int(Q[i,1]*VS_*8)),int(max(1,r*0.75)*8),float(max(0,e)),-1,cv2.LINE_AA,3)
    one=cv2.GaussianBlur(one,(0,0),v['r']*VS_*0.55); hm=np.where(np.abs(one*v.get('h',1))>np.abs(hm),one*v.get('h',1),hm)
if key=='eg':
    ids_=json.load(open('eg_ids.json')); im0=cv2.imread('eg_id.png').astype(np.int32); k_=(im0[...,2]//8)+((im0[...,1]//8)<<5)+((im0[...,0]//8)<<10)
    cnt=np.bincount(k_.ravel(),minlength=len(ids_)+2); okk=np.array([0<i<=len(ids_) and cnt[i]>9000 and not ids_[i-1].startswith(('Hair','Eye','Head','Hand','Bar','Bench','Short','Waist','Neck')) for i in range(len(cnt))])
    A_=okk[k_]; e_=np.zeros(k_.shape,np.uint8); dx=(k_[:,1:]!=k_[:,:-1])&A_[:,1:]&A_[:,:-1]; dy=(k_[1:]!=k_[:-1])&A_[1:]&A_[:-1]; e_[:,1:]|=dx.astype(np.uint8); e_[1:]|=dy.astype(np.uint8)
    n_,l_,st_,_c=cv2.connectedComponentsWithStats(e_,connectivity=8); e_=np.isin(l_,[i for i in range(1,n_) if st_[i,4]>90]).astype(np.uint8)
    g_=cv2.GaussianBlur(cv2.dilate(e_,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),9); g_=cv2.resize(g_/g_.max(),(hm.shape[1],hm.shape[0]),interpolation=cv2.INTER_AREA)
    hm=hm-float(os.environ.get('GRV','1.5'))*g_*(1-np.clip(np.abs(hm)*1.5,0,1))
im_=bpy.data.images.new('veinmap',hm.shape[1],hm.shape[0],float_buffer=True,is_data=True); px=np.ones(hm.shape+(4,),np.float32); px[...,:3]=np.flipud(hm)[...,None]; im_.pixels.foreach_set(px.ravel()); im_.update()
# --- skin
def skin(name,stops):
    m,nt,b=mat(name,'#d9962e',0.46,Subsurface_Weight=0.10,Subsurface_Scale=0.006,Coat_Weight=0.10,Coat_Roughness=0.30)
    b.inputs['Subsurface Radius'].default_value=(1.0,0.35,0.12)
    p=geo(nt); n=noise(nt,16,6,p); base=ramp(nt,n.outputs[0],stops)
    tc=nt.nodes.new('ShaderNodeTexCoord'); ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=im_; ti.interpolation='Cubic'; nt.links.new(tc.outputs['Window'],ti.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.use_clamp=True; ml.inputs[1].default_value=0.30; nt.links.new(ti.outputs[0],ml.inputs[0])
    nt.links.new(ml.outputs[0],mx.inputs['Factor']); nt.links.new(base,mx.inputs['A']); mx.inputs['B'].default_value=lin('#b98a4a'); 
    # creases go warmer and darker
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.018; ao.samples=6; ar=ramp(nt,ao.outputs['AO'],[(0.25,'#8a4a1c'),(0.85,'#ffffff')])
    mu=nt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs['Factor'].default_value=0.85; nt.links.new(mx.outputs['Result'],mu.inputs['A']); nt.links.new(ar,mu.inputs['B'])
    nt.links.new(mu.outputs['Result'],b.inputs['Base Color'])
    bump(nt,b,[(noise(nt,1100,3,p).outputs[0],0.16,0.0007),(noise(nt,130,4,p).outputs[0],0.14,0.0014),(ti.outputs[0],1.0,float(os.environ.get('VH','0.0045')))]); return m
SK=skin('skin',[(0.30,'#c47f22'),(0.70,'#efb845')])
VS=SK
# --- fibres: stretched noise along each muscle's own long axis
def fibvec(nt):
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='fib'; return a.outputs['Vector']
def muscle():
    m,nt,b=mat('muscle','#9c1016',0.34,Coat_Weight=0.55,Coat_Roughness=0.16,Subsurface_Weight=0.12,Subsurface_Scale=0.006)
    v=fibvec(nt); n1=noise(nt,1.0,3,v); 
    s=nt.nodes.new('ShaderNodeVectorMath'); s.operation='SCALE'; s.inputs['Scale'].default_value=0.32; nt.links.new(v,s.inputs[0]); n2=noise(nt,1.0,2,s.outputs[0])
    c=ramp(nt,n1.outputs[0],[(0.30,'#4e0509'),(0.46,'#a3141a'),(0.60,'#cc2a28'),(0.76,'#f0968a')])
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='tend'
    t=ramp(nt,n1.outputs[0],[(0.30,'#8e9aa6'),(0.55,'#dfe4e6'),(0.75,'#ffffff')])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(a.outputs['Fac'],mx.inputs['Factor']); nt.links.new(c,mx.inputs['A']); nt.links.new(t,mx.inputs['B'])
    nt.links.new(mx.outputs['Result'],b.inputs['Base Color'])
    bump(nt,b,[(n2.outputs[0],0.45,0.004),(n1.outputs[0],0.5,0.0016)]); return m
MU=muscle()
BO,nt_,b_=mat('bone','#e6d7b4',0.45,Subsurface_Weight=0.1,Subsurface_Scale=0.01)
HA,_,_=mat('hair','#08080b',0.52)
SHO,_,_=mat('shorts','#101115',0.85); PAD,_,_=mat('pad','#17181c',0.5); ST,_,_=mat('steel','#8d9198',0.35,Metallic=0.9)
CH,_,_=mat('chrome','#d5d9de',0.16,Metallic=1.0); IR,_,_=mat('iron','#1d1f24',0.5,Metallic=0.2)
EY=bpy.data.materials.new('R_eye'); EY.use_nodes=True; EY.node_tree.nodes.clear(); e_=EY.node_tree.nodes.new('ShaderNodeEmission'); o_=EY.node_tree.nodes.new('ShaderNodeOutputMaterial'); EY.node_tree.links.new(e_.outputs[0],o_.inputs[0])
VB,_,_=mat('vein','#43507e',0.25,Coat_Weight=0.5,Subsurface_Weight=0.1,Subsurface_Scale=0.004); AR,_,_=mat('artery','#c01a1c',0.22,Coat_Weight=0.6)
def pick(n):
    for k,m in (('foretend',MU),('fore',MU),('ivory',BO),('hair',HA),('shorts',SHO),('waistband',SHO),('benchpad',PAD),('benchsteel',ST),('barchrome',CH),('chrome',CH),('eyewhite',EY),('plate',IR),('iron',IR)):
        if n.startswith(k): return m
    return SK if n.split('.')[0] in('mus','bone','headmat') else IR
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or not len(o.data.vertices): continue
    old=[s.material.name if s.material else '' for s in o.material_slots]
    for i,n in enumerate(old): o.material_slots[i].material=pick(n)
    for p in o.data.polygons: p.use_smooth=True
    if any(n.startswith('fore') for n in old):
        V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_world); W=V@M[:3,:3].T+M[:3,3]
        c=W.mean(0); U,S,Vt=np.linalg.svd((W-c)[::max(1,len(W)//2000)],full_matrices=False); q=(W-c)@Vt.T
        # follow the muscle's curve: subtract its centre line
        t=q[:,0]; k1=np.polyfit(t,q[:,1],3); k2=np.polyfit(t,q[:,2],3)
        fib=np.stack([t*38,(q[:,1]-np.polyval(k1,t))*950,(q[:,2]-np.polyval(k2,t))*950],1)+hash(o.name)%97
        at=o.data.attributes.new('fib','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',fib.astype(np.float32).ravel())
bpy.context.view_layer.update()
# --- fuse the separate muscle plates into one continuous skin
if os.environ.get('FUSE','1')=='1' and not any(o.type=='MESH' and o.material_slots and o.material_slots[0].material==MU for o in bpy.data.objects):
    dg=bpy.context.evaluated_depsgraph_get(); J=bmesh.new(); 
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.hide_render or not o.material_slots or o.material_slots[0].material!=SK or not len(o.data.polygons): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); J.from_mesh(me); o.hide_render=True; o.hide_viewport=True
    # only what the camera can see
    bmesh.ops.delete(J,geom=[v for v in J.verts if v.co.z<0.74],context='VERTS')
    me=bpy.data.meshes.new('fused'); J.to_mesh(me); J.free(); fo=bpy.data.objects.new('FusedSkin',me); sc.collection.objects.link(fo)
    def md(t,**k):
        m=fo.modifiers.new(t,t); [setattr(m,a,v) for a,v in k.items()]; return m
    VX=float(os.environ.get('VX','0.0020')); CL=float(os.environ.get('CL','0.0032'))
    md('REMESH',mode='VOXEL',voxel_size=VX); md('DISPLACE',strength=CL,mid_level=0); md('REMESH',mode='VOXEL',voxel_size=VX); md('DISPLACE',strength=-CL*0.95,mid_level=0); md('SMOOTH',factor=0.5,iterations=int(os.environ.get('SI','7')))
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(fo.evaluated_get(dg)); fo.modifiers.clear(); fo.data=m2; m2.materials.clear(); m2.materials.append(SK)
    m2.polygons.foreach_set('use_smooth',[True]*len(m2.polygons)); m2.polygons.foreach_set('material_index',[0]*len(m2.polygons)); print('fused skin verts',len(m2.vertices))
    # heal small torn spots: strong local smoothing inside screen-space circles
    W=np.empty(len(m2.vertices)*3); m2.vertices.foreach_get('co',W); W=W.reshape(-1,3); Rm=np.array(cam.matrix_world.to_3x3()); q=(W-np.array(cam.matrix_world.translation))@Rm; hh=cam.data.sensor_height/2/cam.data.lens
    sx=480+q[:,0]/-q[:,2]/hh*270; sy=270-q[:,1]/-q[:,2]/hh*270; w=np.zeros(len(W))
    for cx,cy,r in json.loads(os.environ.get('HEAL','[[834,120,34],[880,183,26],[946,428,34],[731,240,12]]')): w=np.maximum(w,np.clip(1.6-1.6*np.hypot(sx-cx,sy-cy)/r,0,1))
    vg=fo.vertex_groups.new(name='heal'); qz=np.round(w*10).astype(int)
    for k in range(1,11):
        ii=np.where(qz==k)[0]
        if len(ii): vg.add(ii.tolist(),k/10,'REPLACE')
    sm=fo.modifiers.new('h','SMOOTH'); sm.factor=0.6; sm.iterations=90; sm.vertex_group='heal'
    bpy.context.view_layer.update()
# --- veins: screen-space guide points (960x540 frame) dropped onto the surface as raised tubes
R=cam.matrix_world.to_3x3(); C=cam.matrix_world.translation; rt,up,bk=R.col[0],R.col[1],R.col[2]
def ray(x,y):
    h=cam.data.sensor_height/2/cam.data.lens; return (rt*((x-480)/270*h)+up*((270-y)/270*h)-bk).normalized()
key=os.path.basename(f).split('.')[0]; VJ=json.load(open('veins.json')) if os.path.exists('veins.json') else {}
dg=bpy.context.evaluated_depsgraph_get(); rng=np.random.RandomState(5); miss=0; tubes=[]
for v in [q for q in VJ.get(key,[]) if q.get('m','skin')!='skin']:
    P=np.array(v['p'],float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(d[-1]/2.5)+4; u=np.linspace(0,d[-1],n)
    # catmull-ish smooth via repeated averaging, plus organic wobble
    Q=np.stack([np.interp(u,d,P[:,i]) for i in (0,1)],1)
    for _ in range(12): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    w=np.convolve(rng.randn(n+16),np.hanning(9)/np.hanning(9).sum(),'same')[8:8+n]*v.get('wob',3.0); w[0]=w[-1]=0
    T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; Q=Q+np.stack([-T[:,1],T[:,0]],1)*w[:,None]
    pts=[]
    for i,(x,y) in enumerate(Q):
        ok,loc,nr,_,ob,_=sc.ray_cast(dg,C,ray(x,y))
        if not ok or ob.name.startswith('Hair'): miss+=1; continue
        if nr.dot(ray(x,y))>0: nr=-nr
        pts.append((loc,nr,i/(n-1)))
    if len(pts)<4: continue
    L=np.array([p[0] for p in pts]); N=np.array([p[1] for p in pts]); 
    for _ in range(5): L[1:-1]=(L[:-2]+2*L[1:-1]+L[2:])/4; N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    r0=v.get('r',2.0)/1000; tubes.append((L,N,[p[2] for p in pts],r0,v))
for L,N,tt,r0,v in tubes:
    cu=bpy.data.curves.new('vein','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r0; cu.bevel_resolution=5; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(L)-1)
    for i,(l,nn,t) in enumerate(zip(L,N,tt)):
        rr=max(0.05,min(1,t/0.12))*(1-0.55*t if v.get('taper',1) else 1)*min(1,(1-t)/0.10+0.05); sp.points[i].co=(*(l+nn*r0*(rr*(v.get('lift',0.25)+0.0)-(1-min(1,rr*2))*0.6)),1); sp.points[i].radius=rr
    o=bpy.data.objects.new('vein',cu); sc.collection.objects.link(o); cu.materials.append({'skin':VS,'blue':VB,'red':AR}[v.get('m','skin')]); 
    for s in cu.splines: s.use_smooth=True
print('veins',len(tubes),'missed rays',miss)
# --- sweat beads: clear drops scattered on the visible skin
GL,_,_b=mat('water','#f3c464',0.07,Coat_Weight=1.0,Coat_Roughness=0.03,Specular_IOR_Level=1.0)
if SMP and os.environ.get('SWEAT','1')=='1':
    dg=bpy.context.evaluated_depsgraph_get(); bmS=bmesh.new(); ns=0
    for (cx,cy,sx,sy,n) in [(745,165,45,40,40),(800,170,35,50,34),(880,150,80,25,34),(905,240,55,45,44),(810,320,45,60,44),(725,300,30,40,22),(870,440,30,40,16),(490,395,45,22,10)]:
        for _ in range(n):
            x,y=cx+rng.uniform(-1,1)*sx,cy+rng.uniform(-1,1)*sy; ok,loc,nr,_i,ob,_m=sc.ray_cast(dg,C,ray(x,y))
            if not ok or not ob.material_slots or ob.material_slots[0].material!=SK: continue
            if nr.dot(ray(x,y))>0: nr=-nr
            if nr.dot(-ray(x,y))<0.3: continue
            r=float(np.clip(rng.lognormal(-0.05,0.42),0.5,2.4))/1000; q=nr.to_track_quat('Z','Y').to_matrix().to_4x4()
            M=mathutils.Matrix.Translation(loc)@q@mathutils.Matrix.Diagonal((r,r*rng.uniform(1.0,1.5),r*0.62,1)); bmesh.ops.create_icosphere(bmS,subdivisions=3,radius=1,matrix=M); ns+=1
    me=bpy.data.meshes.new('sweat'); bmS.to_mesh(me); o=bpy.data.objects.new('sweat',me); sc.collection.objects.link(o); me.materials.append(GL)
    for p in me.polygons: p.use_smooth=True
    print('sweat',ns)
# --- studio light, placed relative to camera
ctr=C-bk*0.95
def area(d,sz,pw,col):
    l=bpy.data.lights.new('a','AREA'); l.size=sz; l.energy=pw; l.color=lin(col)[:3]; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o)
    p=ctr+rt*d[0]+up*d[1]+bk*d[2]; o.location=p; o.rotation_euler=(ctr-p).to_track_quat('-Z','Y').to_euler()
LG=json.loads(os.environ.get('LG','{}'))
area((-1.3,1.5,0.9),0.7,LG.get('key',74),'#fff1dc'); area((1.4,1.2,-1.2),0.8,LG.get('rim',40),'#ffe9c8'); area((-1.6,-0.2,-1.0),0.8,LG.get('rim2',20),'#a8ccff'); area((-0.5,-0.2,1.6),1.4,LG.get('fill',6),'#ffe6cc')
bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=lin('#8fa3c4'); bg.inputs[1].default_value=LG.get('amb',0.20)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SMP; cy.use_adaptive_sampling=True; cy.max_bounces=5; cy.sample_clamp_indirect=3; cy.filter_width=1.5
cy.use_denoising=True
try: cy.denoiser='OPENIMAGEDENOISE'
except Exception as e: print('denoiser',e)
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=LG.get('exp',0.0)
sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x,sc.render.resolution_y=RW,RH; sc.render.resolution_percentage=100; B_=os.environ.get('CROP')
if B_:
    x0,y0,x1,y1=map(float,B_.split(',')); sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=x0/960,x1/960; sc.render.border_min_y,sc.render.border_max_y=1-y1/540,1-y0/540
sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
