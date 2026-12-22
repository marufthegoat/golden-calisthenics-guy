# v5 model: python3 cel5_scene.py base.blend outprefix  -> passes for 4 views (npz)
import sys,re,math,os,numpy as np,bpy,bmesh,mathutils
from mathutils import Vector
from scipy.spatial import cKDTree
base,pre=sys.argv[1:3]; RW,RH=[int(v) for v in os.environ.get('RS','960,540').split(',')]
bpy.ops.wm.open_mainfile(filepath=base); sc=bpy.context.scene

def Wv(o): return np.array([o.matrix_world@v.co for v in o.data.vertices])
import pickle
REST=pickle.load(open('/tmp/rest.pkl','rb')); 
def rigid(n):
    A=REST[n]; B=Wv(bpy.data.objects[n])[:len(A)]; a=A.mean(0); b=B.mean(0); U,_,Vt=np.linalg.svd((A-a).T@(B-b)); Rr=(Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T); return lambda p:(Rr@(np.asarray(p,float)-a)+b)
def headT(p): return HT(p)
HT=rigid('HeadMerged'); CT=rigid('Descending part of left trapezius muscle') if 'Descending part of left trapezius muscle' in REST else None
props={}
for n in ('Barbell','BarPlates','BenchPad','BenchFrame'):
    if n in bpy.data.objects: props[n]=1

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
Wv0={}
def top(n,k=40): v=Wv(bpy.data.objects[n]); return v
_t=[o for o in bpy.data.objects if o.type=='MESH' and 'first thoracic' in o.name.lower()]; Wv0['nb']=Wv(_t[0]).mean(0) if _t else headT((0,0.045,1.45))
for S,k in (('Left','shL'),('Right','shR')):
    h=Wv(bpy.data.objects[S+' humerus']); e_=np.array([(1 if S=='Left' else -1)*0.205,-0.352,1.07]); q=h[np.argsort(-np.linalg.norm(h-e_,axis=1))[:60]].mean(0); Wv0[k]=q+np.array([0,0.01,0.02])
print('nb',Wv0['nb'],'sh',Wv0['shL'])
J=bmesh.new(); KV=[];KG=[]; shorts=[]
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    vis=not o.hide_render and len(o.data.polygons); n=o.name; mt=o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ''
    if vis and (mt.startswith(('mus','bone','headmat'))) and not n.startswith('HandMerged') and not FOOT.search(n):
        bm=strip(o); g=grp(n); V=np.array([v.co[:] for v in bm.verts]); 
        if not len(V): continue
        kind='arm' if G[g] in('delt','bi','tri','fore') else 'leg' if G[g] in ('quad','ham','knee','calf','shin') or V[:,2].max()<0.8 else 'torso'
        if kind!='arm' and np.abs(V[:,0]).min()>0.15 and V[:,2].max()<1.2: kind='arm'
        pass
        for v,c in zip(bm.verts,V): v.co=c
        pass
        me=bpy.data.meshes.new('t'); bm.to_mesh(me); J.from_mesh(me)
        if g: V=np.array([v.co[:] for v in bm.verts]).reshape(-1,3); KV.append(V); KG.append(np.full(len(V),g))
    elif vis and mt.startswith(('shorts','waistband')):
        bm=strip(o); V=np.array([v.co[:] for v in bm.verts]); pass 
        for v,c in zip(bm.verts,V): v.co=c
        me=bpy.data.meshes.new('S_'+n); bm.to_mesh(me); shorts.append(me)
    eye=n.startswith('Eye') or n in props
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
    KV.append(np.array(V)); KG.append(np.full(len(V),G.index(g)))
# ---------- grip hands: knuckles over the bar, every finger bone centred at (bar radius + finger radius)
BC=np.array([0.002,-0.658,1.118]); RB=0.0195; HS=1.12
for sg in (1,-1):
    e=np.array([sg*0.205,-0.352,1.070]); w=np.array([sg*0.252,-0.548,1.094]); d=(w-e)/np.linalg.norm(w-e)
    def bar(ang,rad,x): a=math.radians(ang); return np.array([sg*x,BC[1]-math.cos(a)*rad,BC[2]+math.sin(a)*rad])   # 0=front, 90=top, 180=back
    X=[0.232,0.257,0.281,0.303]; rf=[0.0128,0.0132,0.0127,0.0114]
    add([(w-d*0.075,0.0275),(w-d*0.02,0.0235),(w+np.array([0,-0.006,0.006]),0.0215)],'fore')
    kn=[bar(120-3*abs(i-1),RB+0.0165,X[i]) for i in range(4)]
    add([(w+np.array([-sg*0.013,-0.004,0.003]),0.0185),(w+np.array([sg*0.013,-0.004,0.003]),0.0180),(kn[0],0.0155),(kn[1],0.0160),(kn[2],0.0155),(kn[3],0.0140)],'hand')
    for i in range(4):
        r=rf[i]; A=[118-3*abs(i-1),84,50,18,-14,-46,-74+(10 if i==3 else 0)]; K=[bar(q,RB+r*0.98,X[i]) for q in A]
        for k in range(len(A)-1): add([(K[k],r*(1.08 if k==0 else 1.0-0.02*k)),(K[k+1],r*(1.0-0.02*(k+1)))],'f%d'%(i+1))
    tx=0.205; T=[w+np.array([-sg*0.020,-0.022,-0.002]),bar(196,RB+0.0150,0.213),bar(232,RB+0.0135,tx),bar(272,RB+0.0128,tx+0.006),bar(306,RB+0.0120,tx+0.014)]; R_=[0.0170,0.0150,0.0138,0.0128,0.0112]
    for k in range(4): add([(T[k],R_[k]),(T[k+1],R_[k+1])],'thumb')
# ---------- inner volumes: no pits, sloped traps, solid knees
NB=Wv0['nb']; add([(headT((0,0.050,1.600)),0.050),(headT((0,0.045,1.53)),0.044),(NB,0.050)],'neck')
for sg in (1,-1):
    SH=Wv0['shL' if sg>0 else 'shR']; a_=headT((sg*0.026,0.036,1.525)); m_=NB*0.55+SH*0.45+np.array([0,0,0.004]); add([(a_,0.030),(NB+np.array([sg*0.045,0,0.012]),0.036),(m_,0.030)],'trap')
KV=np.concatenate(KV); KG=np.concatenate(KG)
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
side=np.where(V[:,0]>0.004,0,1); lb=lab.astype(float)+100*np.where(np.isin(lab,[G.index(x) for x in('neck','head','trap','lat','abs')]),0,side)
attr(m,'idv','FLOAT',lb); attr(m,'nsv','FLOAT_VECTOR',Ns)
def plain(o,idn):
    me=o.data; N=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',N); attr(me,'idv','FLOAT',np.full(len(me.vertices),idn)); attr(me,'nsv','FLOAT_VECTOR',N)
# ---------- shorts: clean lofted garment
def loft(bm,R,n=56):
    rs=[[bm.verts.new((cx+a*math.copysign(abs(math.cos(q))**0.86,math.cos(q)),cy+b*math.copysign(abs(math.sin(q))**0.9,math.sin(q)),z)) for q in np.linspace(0,2*math.pi,n,endpoint=False)] for (z,cx,cy,a,b) in R]
    for p,q in zip(rs,rs[1:]):
        for j in range(n): bm.faces.new((p[j],p[(j+1)%n],q[(j+1)%n],q[j]))
    bm.faces.new(rs[0]); bm.faces.new(rs[-1])
Jb=bmesh.new(); loft(Jb,[(0.955,0,0.020,0.152,0.112),(0.91,0,0.022,0.166,0.124),(0.86,0,0.024,0.180,0.132),(0.81,0,0.020,0.182,0.127),(0.765,0,0.014,0.150,0.105)])
for sg in (1,-1): loft(Jb,[(0.88,sg*0.088,0.022,0.082,0.120),(0.80,sg*0.093,0.018,0.093,0.127),(0.71,sg*0.099,0.010,0.097,0.123),(0.640,sg*0.102,0.007,0.099,0.121)])
bmesh.ops.recalc_face_normals(Jb,faces=Jb.faces); me=bpy.data.meshes.new('sh'); Jb.to_mesh(me); so=bpy.data.objects.new('Shorts',me); sc.collection.objects.link(so)
md(so,'REMESH',mode='VOXEL',voxel_size=0.003); md(so,'SMOOTH',factor=0.6,iterations=40); bake(so); plain(so,300)
_a=np.where(co(so.data)[:,2]>0.927,301,300); so.data.attributes['idv'].data.foreach_set('value',_a.astype(np.float32))
bm=bmesh.new(); bm.from_mesh(fo.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.z<0.925 and abs(v.co.x)<0.24 and v.co.y>-0.22 and v.index not in HANDV)],context='VERTS'); bm.to_mesh(fo.data); bm.free()
bpy.context.view_layer.update()
# ---------- hair: few big locks over a cap
def lock(p0,p1,p2,w,th,idn,sec=14,n=20):
    p0,p1,p2=map(np.array,(p0,p1,p2)); bm=bmesh.new(); rings=[]; C=np.array([0,0.0,1.655])
    for i in range(n):
        t=i/(n-1); c=(1-t)**2*p0+2*t*(1-t)*p1+t*t*p2; T=2*(1-t)*(p1-p0)+2*t*(p2-p1); T/=np.linalg.norm(T)+1e-9
        o=c-C; o-=T*(o@T); o/=np.linalg.norm(o)+1e-9; s=np.cross(T,o); k=(1-t**1.45)*(0.80+0.8*t if t<0.25 else 1)+0.004
        rings.append([bm.verts.new(c+s*math.cos(q)*w*k+o*math.sin(q)*th*k) for q in np.linspace(0,2*math.pi,sec,endpoint=False)])
    for a,b in zip(rings,rings[1:]):
        for j in range(sec): bm.faces.new((a[j],a[(j+1)%sec],b[(j+1)%sec],b[j]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    [setattr(v_,'co',headT(v_.co)) for v_ in bm.verts]; me=bpy.data.meshes.new('lock'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('Lock%d'%idn,me); sc.collection.objects.link(o); plain(o,400+idn)
bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1,matrix=mathutils.Matrix.Translation((0,0.002,1.664))@mathutils.Matrix.Diagonal((0.093,0.120,0.104,1)))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.z<1.694 and v.co.y<-0.040) or v.co.z<1.618 or (v.co.z<1.668 and v.co.y<0.040)],context='VERTS'); [setattr(v_,'co',headT(v_.co)) for v_ in bm.verts]; me=bpy.data.meshes.new('cap'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('Cap',me); sc.collection.objects.link(o); plain(o,400)
LK=eval(open('locks.py').read())
for i,(a,b,c,w,t) in enumerate(LK): lock(a,b,c,w,t,i+1)
for o in eyes:
    me=o.data.copy(); me.transform(o.matrix_world); o.matrix_world=mathutils.Matrix.Identity(4); E=co(me); c=(E.min(0)+E.max(0))/2; c[2]+=0.002; E=c+(E-c)*np.array([1.2,1.0,1.24])+np.array([0,-0.0015,0]); me.vertices.foreach_set('co',E.ravel()); o.data=me; plain(o,350)
for i,n in enumerate(('Barbell','BarPlates','BenchPad','BenchFrame')):
    if n in props:
        o=bpy.data.objects[n]; bm=strip(o); o.modifiers.clear(); me=bpy.data.meshes.new(n); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.data=me; o.matrix_world=mathutils.Matrix.Identity(4); plain(o,500+i)
# red anatomy, same pose, own layer
with bpy.data.libraries.load(os.path.abspath('er.blend')) as (src,dst): dst.objects=[n for n in src.objects]
ana=[]
for o in dst.objects:
    if o is None: continue
    if o.type=='MESH' and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.split('.')[0] in('foretend','ivory') and not o.hide_render:
        iv=o.material_slots[0].material.name.startswith('ivory'); sc.collection.objects.link(o); bpy.context.view_layer.update(); td=np.zeros(len(o.data.vertices)); 
        if 'tend' in o.data.attributes: o.data.attributes['tend'].data.foreach_get('value',td)
        W=Wv(o); 
        bm=strip(o); nv=len(bm.verts); me=bpy.data.meshes.new('A'); bm.to_mesh(me); W2=np.array([v.co[:] for v in bm.verts]); td=td[cKDTree(W).query(W2)[1]]
        o2=bpy.data.objects.new('Ana%d'%len(ana),me); sc.collection.objects.link(o2); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); c=W2.mean(0); _,_,Vt=np.linalg.svd((W2-c)[::max(1,len(W2)//1500)],full_matrices=False); q=(W2-c)@Vt.T; t=q[:,0]; q1=q[:,1]-np.polyval(np.polyfit(t,q[:,1],3),t); q2=q[:,2]-np.polyval(np.polyfit(t,q[:,2],3),t)
        plain(o2,600+len(ana)); attr(me,'fbv','FLOAT_VECTOR',np.stack([(t-t.min())/max(np.ptp(t),1e-5),q1+0.6*q2,np.full(len(t),2.0) if iv else td],1)); ana.append(o2); bpy.data.objects.remove(o)
    else: bpy.data.objects.remove(o)
print('anatomy pieces',len(ana))
# ---------- pass rendering
def emit(name,src):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0])
    if src=='pos': s=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    else: a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=src; s=a.outputs['Vector' if src=='nsv' else 'Fac']
    nt.links.new(s,e.inputs[0]); return m
MT={k:emit('E'+k,k) for k in('idv','nsv','pos')}
dm=bpy.data.materials.new('dif'); dm.use_nodes=True; dm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,1,1,1); dm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; MT['cast']=dm
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
sun=bpy.data.lights.new('sun','SUN'); sun.angle=0.02; sun.energy=math.pi; so_=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so_)
sc.world.use_nodes=True; b=[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0]
for l in list(b.inputs[0].links)+list(b.inputs[1].links): sc.world.node_tree.links.remove(l)
b.inputs[0].default_value=(0,0,0,1); b.inputs[1].default_value=0
sc.render.engine='CYCLES'; cy=sc.cycles; cy.max_bounces=0; cy.use_denoising=False; cy.use_adaptive_sampling=False; cy.pixel_filter_type='BOX'; cy.filter_width=0.01
sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='32'
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=RW,RH,100
cam=sc.camera; cd=cam.data; sc.render.resolution_x,sc.render.resolution_y=RW,RH; MT['fbv']=emit('Efbv','fbv')
MT['fbv'].node_tree.nodes.clear(); nt=MT['fbv'].node_tree; e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); a_=nt.nodes.new('ShaderNodeAttribute'); a_.attribute_name='fbv'; nt.links.new(a_.outputs['Vector'],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
body=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o not in ana]
C_=eval(os.environ['CAMP']); hc=Vector(headT((0,-0.01,1.62)))
az,el_=math.radians(C_['az']),math.radians(C_['el']); D=Vector((math.sin(az)*math.cos(el_),-math.cos(az)*math.cos(el_),math.sin(el_))); ctr=hc+Vector(C_['off']); cd.type='PERSP'; cd.lens=C_['lens']; cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cam.parent=None; cam.location=ctr+D*C_['dist']; cam.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler(); cd.clip_end=100; bpy.context.view_layer.update()
R=np.array(cam.matrix_world.to_3x3()); rt=Vector(R[:,0]); Ld=(Vector(R[:,2])*0.50-rt*0.45+Vector((0,0,0.85))).normalized(); so_.rotation_euler=(-Ld).to_track_quat('-Z','Y').to_euler(); out={}
for tag,show,keys in (('',body,('idv','nsv','pos','cast')),('r_',ana,('idv','nsv','fbv'))):
    if tag and os.environ.get('NORED'): continue
    for o in body+ana: o.hide_render=o not in show
    for k in keys:
        for o in show: o.data.materials.clear(); o.data.materials.append(MT[k]); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
        cy.samples=6 if k=='cast' else 1; f='/tmp/p5_%s.exr'%k; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; a=np.empty(RW*RH*4,np.float32); im.pixels.foreach_get(a); a=np.flipud(a.reshape(RH,RW,4)); out[tag+k]=a[...,:3].copy() if k in('nsv','pos','fbv') else a[...,0].copy()
        if k=='idv': out[tag+'a']=a[...,3].copy()
        bpy.data.images.remove(im)
np.savez('%s_pose.npz'%pre,L=np.array(Ld),D=np.array(D),rt=np.array(rt),R=R,C=np.array(cam.matrix_world.translation),F=cd.lens/24.0,HA=np.array([headT(p) for p in((0,0,0),(1,0,0),(0,1,0),(0,0,1))]),**out); print('pose done')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('pose_curl_v5.blend'))
