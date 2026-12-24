# v5 model: python3 cel5_scene.py base.blend outprefix  -> passes for 4 views (npz)
import sys,re,math,os,numpy as np,bpy,bmesh,mathutils
from mathutils import Vector
from scipy.spatial import cKDTree
base,pre=sys.argv[1:3]; RW,RH=1500,3000
bpy.ops.wm.open_mainfile(filepath=base); sc=bpy.context.scene
el=[float(v) for v in os.environ['EL'].split(',')]; wr=[float(v) for v in os.environ['WR'].split(',')]
G=['none','neck','head','trap','scap','lat','pec','delt','bi','tri','fore','abs','obl','quad','ham','knee','calf','shin','hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC']
def grp(n):
    n=n.lower()
    R=[('head|planar','head'),('external ear','ear'),('deltoid','delt'),('pectoralis','pec'),('biceps brachii|brachialis|coracobr','bi'),('triceps brachii|anconeus','tri'),
       ('brachioradialis|carpi|pronator|supinator|pollicis|indicis|digitorum superf|digitorum profund|of .* wrist|digiti minimi mus|extensor digitorum mus','fore'),
       ('rectus abdominis|rectus sheath|sheath|obliquefront|pyramidalis|linea alba','abs'),('oblique|serratus anterior|transversus abd|intercostal|rib','obl'),
       ('trapezius','trap'),('infraspinatus|teres|supraspinatus|subscap|scapula|rhomboid','scap'),('latissimus|erector|iliocostalis|longissimus|multifid|serratus posterior|vertebra|sacrum','lat'),
       ('sternocleid|platysma|neckfill|scalene|hyoid|splenius|semispinalis|levator|thyro|crico|omohy','neck'),
       ('vastus|rectus femoris|sartorius|tensor|iliotib','quad'),('biceps femoris|semitend|semimem|gracilis|adductor|gluteus|pectineus','ham'),('patell','knee'),
       ('gastrocnem|soleus|calcaneal|plantaris|popliteus','calf'),('tibialis|tibia|fibula|peroneus|fibularis|digitorum longus|hallucis longus','shin')]
    for r,g in R:
        if re.search(r,n): return G.index(g)
    return 0
FOOT=re.compile('foot|toe|calcaneus|talus|hallucis brevis|abductor hallucis|digitorum brevis|navicular|cuneiform|cuboid|metatarsal|plantar|quadratus plantae',re.I)
def strip(o):
    for m in list(o.modifiers):
        if m.type=='SOLIDIFY': o.modifiers.remove(m)
    ix=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name.startswith('outline')]
    bm=bmesh.new(); bm.from_mesh(o.data); 
    if ix: bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.material_index in ix],context='FACES')
    bm.transform(o.matrix_world); return bm
def b01(z,c,s): return np.exp(-((z-c)/s)**2)
WAIST=float(os.environ.get('WAIST','0.15')); LEG=float(os.environ.get('LEG','0.09'))
def shape(V,g):
    V=V.copy(); z=V[:,2]
    if g in ('torso','shorts'):
        k=1+WAIST*b01(z,1.03,0.095)*np.clip((0.21-np.abs(V[:,0]))/0.04,0,1); 
        if g=='shorts': k=np.where(z<0.90,1-0.05*np.clip((0.90-z)/0.2,0,1),1+WAIST*b01(z,1.03,0.095)*0.95)
        V[:,0]*=k
    if g=='leg':
        cx=np.sign(V[:,0])*np.interp(z,[0.05,0.3,0.5,0.9],[0.07,0.075,0.078,0.09]); cy=np.interp(z,[0.05,0.3,0.5,0.9],[0.02,0.02,0.01,0.01]); k=1+LEG*np.clip((z-0.16)/0.12,0,1)-0.17*b01(z,0.125,0.065)+0.05*b01(z,0.36,0.07); med=np.abs(V[:,0])<np.abs(cx); V[:,0]=cx+(V[:,0]-cx)*np.where(med,np.minimum(k,1.0)-0.10*b01(z,0.36,0.10),k); V[:,1]=cy+(V[:,1]-cy)*k
    return V
ANG=math.radians(36); SHJ=np.array([.172,.012,1.405]); s3=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def AP(V,g,inv=False):                # hold the arms away from the ribs before anything is fused
    V=np.asarray(V,float); sg=np.where(V[:,0]>0,1,-1.); ax=np.abs(V[:,0]); z=V[:,2]
    if g in('bi','tri','fore','hand','f1','f2','f3','f4','thumb'): w=np.ones(len(V)) if (inv or g not in('bi','tri')) else s3((1.455-z)/.08)
    elif g=='delt': w=s3((1.500-z)/.24)*s3((ax-.10)/.09)
    elif g=='pec': w=.6*s3((ax-.125)/.065)*s3((1.45-z)/.08)
    elif g in('lat','scap'): w=.55*s3((ax-.155)/.05)*s3((z-1.24)/.08)
    else: return V
    a=ANG*w*(-1 if inv else 1); x=ax-SHJ[0]; q=z-SHJ[2]; o=V.copy(); o[:,0]=sg*(SHJ[0]+x*np.cos(a)-q*np.sin(a)); o[:,2]=SHJ[2]+x*np.sin(a)+q*np.cos(a); return o
el=list(AP([el],'fore')[0]); wr=list(AP([wr],'fore')[0]); K0=[]
J=bmesh.new(); KV=[];KG=[]; shorts=[]
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    vis=not o.hide_render and len(o.data.polygons); n=o.name; mt=o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ''
    if vis and (mt.startswith(('mus','bone','headmat'))) and not n.startswith('HandMerged') and not FOOT.search(n):
        bm=strip(o); g=grp(n); V=np.array([v.co[:] for v in bm.verts]); 
        if not len(V): continue
        kind='arm' if G[g] in('delt','bi','tri','fore') else 'leg' if G[g] in ('quad','ham','knee','calf','shin') or V[:,2].max()<0.8 else 'torso'
        if kind!='arm' and np.abs(V[:,0]).min()>0.15 and V[:,2].max()<1.2: kind='arm'
        V=shape(V,kind); V0_=V.copy(); gn=G[g] if (g and G[g] in('bi','tri','fore','delt','pec','lat','scap')) else ('tri' if re.search('triceps|humerus|anconeus|biceps b|brachial',n.lower()) else 'fore' if kind=='arm' else ''); V=AP(V,gn)
        for v,c in zip(bm.verts,V): v.co=c
        ok_=V[:,2]>=.075; bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0.075],context='VERTS')
        me=bpy.data.meshes.new('t'); bm.to_mesh(me); J.from_mesh(me)
        if g: KV.append(V[ok_]); K0.append(V0_[ok_]); V=V[ok_]; KG.append(np.full(len(V),g))
    elif vis and mt.startswith(('shorts','waistband')):
        bm=strip(o); V=np.array([v.co[:] for v in bm.verts]); V=shape(V,'shorts'); 
        for v,c in zip(bm.verts,V): v.co=c
        me=bpy.data.meshes.new('S_'+n); bm.to_mesh(me); shorts.append(me)
    eye=n.startswith('Eye')
    if not eye and o.name in bpy.data.objects: bpy.data.objects.remove(o)
eyes=[o for o in bpy.data.objects if o.name.startswith('Eye')]
# ---------- primitives
def hull(pts,seg=2):
    bm=bmesh.new()
    for p,r in pts:
        r=(r,r,r) if np.isscalar(r) else r
        bmesh.ops.create_icosphere(bm,subdivisions=seg,radius=1,matrix=mathutils.Matrix.Translation(Vector(p))@mathutils.Matrix.Diagonal((*r,1)))
    h=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.delete(bm,geom=[g for g in h['geom_interior'] if isinstance(g,bmesh.types.BMVert) and g.is_valid],context='VERTS'); return bm
PARTS=[]
def add(pts,g):
    bm=hull(pts); me=bpy.data.meshes.new('p'); bm.to_mesh(me); J.from_mesh(me); V=[]
    # dense label samples along the part
    P=np.array([p for p,_ in pts],float); R=[r if np.isscalar(r) else max(r) for _,r in pts]
    for i in range(len(P)):
        for j in range(i,len(P)):
            for t in np.linspace(0,1,8):
                c=P[i]*(1-t)+P[j]*t; r=R[i]*(1-t)+R[j]*t
                for d in np.random.RandomState(1).randn(26,3): V.append(c+d/np.linalg.norm(d)*r)
    KV.append(np.array(V)); K0.append(AP(np.array(V),g,True) if g in('fore','hand','f1','f2','f3','f4','thumb') else np.array(V)); KG.append(np.full(len(V),G.index(g)))
# ---------- hands: relaxed, blocky, clear thumb
for sg in (1,-1):
    e=np.array([sg*el[0],el[1],el[2]]); w=np.array([sg*wr[0],wr[1],wr[2]]); d=(w-e)/np.linalg.norm(w-e)
    d=d*1.0; d/=np.linalg.norm(d)
    a=math.radians(float(os.environ.get('HROT','38')))          # how much the back of the hand turns to the front
    n=np.array([sg*math.cos(a),-math.sin(a),0.0]); n-=d*(n@d); n/=np.linalg.norm(n)     # back-of-hand normal
    t=np.cross(d,n)*sg; t=t/np.linalg.norm(t); 
    if t[1]>0: t=-t                                               # thumb side points forward
    HS=1.18
    def P(L,T,N): return w+(d*L+t*T+n*N)*HS
    add([(w-d*0.055,0.0255),(P(0.005,0.0,0.0),0.0235),(P(0.012,0.012,0),0.0190),(P(0.012,-0.012,0),0.0190)],'fore')
    add([(P(0.010,0.014,0.0),0.0175),(P(0.010,-0.014,0.0),0.0175),(P(0.088,0.030,0.002),0.0145),(P(0.082,-0.030,0.000),0.0135),(P(0.050,0.030,0),0.0150),(P(0.050,-0.028,0),0.0150)],'hand')
    F=[(0.088,0.0305,(0.040,0.026,0.020),0.0112),(0.092,0.0105,(0.044,0.029,0.021),0.0116),(0.089,-0.0098,(0.041,0.027,0.020),0.0111),(0.082,-0.0290,(0.033,0.021,0.018),0.0100)]
    for i,(L0,T0,ls,r) in enumerate(F):
        p=P(L0,T0,0.001); ang=math.radians(16+4*i); dd=d*math.cos(ang)-n*math.sin(ang); pts=[p]
        for k,l in enumerate(ls):
            q=pts[-1]+dd*l*HS+t*(-0.0004*(i-1)*0); pts.append(q); ang+=math.radians((26,18,0)[k]+3*i); dd=d*math.cos(ang)-n*math.sin(ang)
        for k in range(3): add([(pts[k],r*(1.05-0.06*k)),(pts[k+1],r*(0.99-0.07*k))],'f%d'%(i+1))
    b=P(0.022,0.024,-0.008); m=P(0.056,0.052,-0.016); m2=P(0.084,0.060,-0.024); tp=P(0.106,0.060,-0.031)
    add([(b,0.0170),(m,0.0135)],'thumb'); add([(m,0.0130),(m2,0.0122)],'thumb'); add([(m2,0.0122),(tp,0.0105)],'thumb')
# ---------- feet: heel, arch, ball, big toe + stepped toes
for sg in (1,-1):
    _a=math.radians(13); q=lambda x,y,z:(sg*(0.072+(x-0.072)*math.cos(_a)+(y-0.02)*math.sin(_a)),0.02-(x-0.072)*math.sin(_a)+(y-0.02)*math.cos(_a),z)
    add([(q(0.071,0.014,0.115),0.0265),(q(0.072,0.018,0.075),0.0290),(q(0.074,0.032,0.034),0.0330)],'foot')
    add([(q(0.072,0.006,0.070),0.0285),(q(0.074,0.036,0.032),0.0310),(q(0.090,-0.045,0.040),0.0300),(q(0.092,-0.045,0.024),0.0230)],'foot')
    add([(q(0.090,-0.040,0.040),0.0290),(q(0.098,-0.045,0.022),0.0210),(q(0.099,-0.100,0.023),0.0225),(q(0.142,-0.085,0.017),0.0165),(q(0.118,-0.020,0.018),0.0170)],'foot')
    add([(q(0.101,-0.105,0.022),0.0200),(q(0.110,-0.140,0.018),0.0175),(q(0.114,-0.156,0.0165),0.0155)],'toeB')
    for ti,(x0,y0,x1,y1,r) in enumerate(((0.121,-0.104,0.1375,-0.152,0.0122),(0.133,-0.098,0.1520,-0.141,0.0116),(0.143,-0.090,0.1640,-0.126,0.0110),(0.150,-0.080,0.1730,-0.107,0.0102))): add([(q(x0,y0,0.017),r*1.15),(q(x1,y1,0.0125),r)],('toes','toeC')[ti%2])
# ---------- inner volumes: no pits, sloped traps, solid knees
add([((0,0.058,1.605),(0.056,0.050,0.045)),((0,0.056,1.52),(0.047,0.036,0.05)),((0,0.050,1.45),(0.055,0.04,0.05))],'neck')
for sg in (1,-1):
    add([((sg*0.026,0.034,1.525),0.030),((sg*0.050,0.032,1.486),0.036),((sg*0.110,0.026,1.449),0.034)],'trap'); add([((sg*0.050,0.032,1.482),0.036),((sg*0.112,0.024,1.448),0.034),((sg*0.182,0.016,1.413),0.034)],'trap')
    add([((sg*0.088,-0.010,0.520),(0.046,0.040,0.04)),((sg*0.087,-0.012,0.470),(0.048,0.044,0.04)),((sg*0.085,-0.006,0.420),(0.044,0.040,0.04))],'knee')
add([((0,-0.010,1.20),(0.120,0.070,0.08)),((0,-0.012,1.06),(0.118,0.070,0.10)),((0,0.0,0.97),(0.130,0.080,0.06))],'abs') if 0 else None
_b=hull([((0,-0.004,1.20),(0.120,0.072,0.08)),((0,-0.008,1.06),(0.122,0.072,0.10)),((0,0.004,0.97),(0.135,0.085,0.06))]); _m=bpy.data.meshes.new('c'); _b.to_mesh(_m); J.from_mesh(_m)
# ---------- neck plug closes the hole behind the jaw/ear
add([((0,0.012,1.44),(0.052,0.048,0.04)),((0,0.022,1.52),(0.049,0.047,0.04)),((0,0.030,1.60),(0.052,0.055,0.04))],'neck')
K0=np.concatenate(K0); KV=np.concatenate(KV); KG=np.concatenate(KG)
me=bpy.data.meshes.new('f'); J.to_mesh(me); fo=bpy.data.objects.new('Skin',me); sc.collection.objects.link(fo)
def md(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,v) for a,v in k.items()]
def bake(o):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m; m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); return m
VX=0.0024; CL=0.0055
md(fo,'REMESH',mode='VOXEL',voxel_size=VX); md(fo,'DISPLACE',strength=CL,mid_level=0); md(fo,'REMESH',mode='VOXEL',voxel_size=VX); md(fo,'DISPLACE',strength=-CL*0.98,mid_level=0); m=bake(fo)
def co(m): a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); return a.reshape(-1,3)
# drop loose islands, then body gets heavy smoothing, hands/feet/face light smoothing
bm=bmesh.new(); bm.from_mesh(m); seen=set(); isl=[]
bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); c=[]
    while st:
        x=st.pop(); c.append(x)
        for ed in x.link_edges:
            y=ed.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(c)
isl.sort(key=len,reverse=True); print('islands',[len(i) for i in isl[:6]]); 
kill=[v for c in isl[1:] if len(c)<20000 for v in c]; bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(m); bm.free()
V=co(m); _,ii=cKDTree(KV).query(V); lab=KG[ii]
fine=np.isin(lab,[G.index(x) for x in ('hand','f1','f2','f3','f4','thumb','foot','toeB','toes','toeC','head','ear')]); 
vb=fo.vertex_groups.new(name='body'); vb.add(np.where(~fine)[0].tolist(),1,'REPLACE'); vf=fo.vertex_groups.new(name='fine'); vf.add(np.where(fine)[0].tolist(),1,'REPLACE')
md(fo,'SMOOTH',factor=0.6,iterations=int(os.environ.get('SB','85')),vertex_group='body'); md(fo,'SMOOTH',factor=0.5,iterations=5,vertex_group='fine'); m=bake(fo)
V=co(m); print('skin verts',len(V))
# extra-smooth copy only for shading normals
sh=bpy.data.objects.new('Sh',m.copy()); sc.collection.objects.link(sh); md(sh,'SMOOTH',factor=0.7,iterations=int(os.environ.get('SN','160'))); ms=bake(sh); Ns=np.empty(len(ms.vertices)*3); ms.vertices.foreach_get('normal',Ns); Ns=Ns.reshape(-1,3).astype(np.float32); bpy.data.objects.remove(sh)
def attr(me,name,typ,val):
    a=me.attributes.new(name,typ,'POINT'); a.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',np.asarray(val,np.float32).ravel())
HANDV=set(np.where(np.isin(lab,[G.index(x) for x in ('hand','f1','f2','f3','f4','thumb','fore')]))[0].tolist())
side=np.where(V[:,0]>0,0,1); lb=lab.astype(float)+100*np.where(np.isin(lab,[G.index(x) for x in('neck','head','trap','lat','abs')]),0,side)
_d,_i=cKDTree(KV).query(V,k=10); _w=1/(_d+2e-3); _w/=_w.sum(1,keepdims=True); attr(m,'cn','FLOAT_VECTOR',V+((K0-KV)[_i]*_w[...,None]).sum(1)); attr(m,'idv','FLOAT',lb); attr(m,'nsv','FLOAT_VECTOR',Ns)
def plain(o,idn):
    me=o.data; N=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',N); attr(me,'idv','FLOAT',np.full(len(me.vertices),idn)); attr(me,'nsv','FLOAT_VECTOR',N)
for q in list(bpy.data.objects):
    if q is not fo: bpy.data.objects.remove(q)
print('EW',el,wr); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('v8/model_A.blend'))
