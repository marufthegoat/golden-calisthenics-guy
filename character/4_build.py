# fused skin + muscle map + shorts + hair + eyes + real skeleton -> golden_guy.blend / .glb
import bpy,bmesh,numpy as np,pickle,re,math
from mathutils import Vector,Matrix
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
P,hb=pickle.load(open('parts.pkl','rb')); J,_=pickle.load(open('joints.pkl','rb')); J={k:np.array(v,float) for k,v in J.items()}
for k in list(J):                                                            # joints mirrored, so left and right behave the same
    if k[0]=='L' and 'R'+k[1:] in J: a=(J[k]+J['R'+k[1:]]*[-1,1,1])/2; J[k]=a; J['R'+k[1:]]=a*[-1,1,1]
for k in('pel','pelb','chest','nb','hd','top'): J[k][0]=0
swap=lambda n:(re.sub(r'\bleft\b','right',n).replace('Left','Right') if not re.search(r'(F\d|Merged|Eye|Leg)L$',n) else n[:-1]+'R')
# ---- fingers from the bones, left hand, mirrored
def seg(n,ref):
    v=hb[n]; c=v.mean(0); d=np.linalg.svd(v-c,full_matrices=False)[2][0]; t=(v-c)@d; a,b=c+d*t.min(),c+d*t.max(); return (a,b) if np.linalg.norm(a-ref)<np.linalg.norm(b-ref) else (b,a)
FN=['index','middle','ring','little']; MC=['second','third','fourth','fifth']; FJ={}
for f,m in zip(FN,MC):
    a,b=seg('Left %s metacarpal bone'%m,J['Lwr']); p=[a,b]
    for q in('Proximal','Middle','Distal'): p.append(seg('%s phalanx of left %s finger'%(q,f),p[-1])[1])
    FJ[f]=p
a,b=seg('Left first metacarpal bone',J['Lwr']); p=[a,b]
for q in('Proximal','Distal'): p.append(seg('%s phalanx of left thumb'%q,p[-1])[1])
FJ['thumb']=p
# ---- scene keeps the old look (materials, camera, colour settings), everything else goes
bpy.ops.wm.open_mainfile(filepath='rest6.blend'); sc=bpy.context.scene
hairs=[(n,V,F) for n,V,F in P if n.startswith('Hair')]
for o in list(bpy.data.objects):
    if o.type!='CAMERA': bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load('/home/claude/yt/b3d/rig/skin.blend') as (s,d): d.objects=['Body']
B=bpy.data.objects['Body']; sc.collection.objects.link(B); M={k:bpy.data.materials[k] for k in('mus','headmat','hair','shorts','waistband','eyewhite')}
b=bmesh.new(); b.from_mesh(B.data); seen=set(); isl=[]
for v in b.verts:
    if v in seen: continue
    st=[v]; c=[v]; seen.add(v)
    while st:
        for e in st.pop().link_edges:
            w=e.verts[0] if e.verts[0] not in seen else e.verts[1]
            if w not in seen: seen.add(w); st.append(w); c.append(w)
    isl.append(c)
isl.sort(key=len); bmesh.ops.delete(b,geom=[v for c in isl[:-1] for v in c],context='VERTS'); b.to_mesh(B.data); b.free(); me=B.data
nv,nf=len(me.vertices),len(me.polygons); V=np.empty(nv*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); FC=np.empty(nf*3); me.polygons.foreach_get('center',FC); FC=FC.reshape(-1,3); FN_=np.empty(nf*3); me.polygons.foreach_get('normal',FN_); FN_=FN_.reshape(-1,3)
if (FN_*(FC-FC.mean(0)))[:,1].mean()<0: me.flip_normals(); FN_=-FN_
# ---- muscle map: every face takes the name of the muscle it was made from, then borders are calmed
skip=lambda n:n.startswith(('Hair','Eye','Shorts','Waistband')) or n in('NeckFill',)
pts,nrm,lab,names=[],[],[],[]; PB,_=pickle.load(open('parts_back.pkl','rb')); PB={n:(v,f) for n,v,f in PB}      # the back is mapped from the version with full lower traps
for n,v,f in P:
    back_=n in PB and any(k in n.lower() for k in('trapez','latiss','rhomboid','infraspin','teres','erector','thoracolumbar'))
    if back_: v,f=PB[n]
    if skip(n) or v[:,0].mean()<-.004: continue
    t=v[f]; c=t.mean(1); m=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12; k=c[:,0]>-.004
    if not k.any(): continue
    names.append(n); pts.append(c[k]); nrm.append(m[k]); lab.append(np.full(k.sum(),len(names)-1))
base=len(names)
for k in range(1,5): names.append('HandMergedF%dL'%k)
names.append('HandMergedF5L'); hi_=names.index('HandMergedL')
pts,nrm,lab=np.vstack(pts),np.vstack(nrm),np.concatenate(lab); K=cKDTree(pts); Q=FC*[1,1,1]; right=FC[:,0]<0; Q[right,0]*=-1; Nq=FN_.copy(); Nq[right,0]*=-1
d,i=K.query(Q,k=24); w=np.exp(-(d/.0022))*np.clip((nrm[i]*Nq[:,None]).sum(2),.02,1); W=np.zeros((nf,len(names)))
for j in range(24): np.add.at(W,(np.arange(nf),lab[i[:,j]]),w[:,j])
W/=W.sum(1,keepdims=True)+1e-12
# the back is read from outside in, so the lower traps lie over the lats and form their V
from mathutils.bvhtree import BVHTree
vv,ff,ow,o0=[],[],[],0
for n,(v,f) in PB.items():
    if n in names and v[:,0].mean()>-.004 and any(k in n.lower() for k in('trapez','latiss','rhomboid','infraspin','teres','erector','thoracolumbar','deltoid','triceps','oblique','gluteus')): vv.append(v); ff.append(f+o0); ow+=[names.index(n)]*len(f); o0+=len(v)
BT=BVHTree.FromPolygons(np.vstack(vv).tolist(),np.vstack(ff).tolist()); nb_=0
for q in np.where((Nq[:,1]>.25)&(Q[:,2]>1.0)&(Q[:,2]<1.50)&(Q[:,0]<.17))[0]:
    p_=Vector(Q[q]); n_=Vector(Nq[q]); h_=BT.ray_cast(p_+n_*.03,-n_,.06)
    if h_[2] is not None: W[q]=0; W[q,ow[h_[2]]]=1; nb_+=1
print('back faces read',nb_)
def sd(p,a,b): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)
sg=[]
for k,f in enumerate(FN):
    p=FJ[f]; mk=p[0]+(p[1]-p[0])*.62; sg.append((p[0],mk,0)); sg.append((mk,p[1],k+1)); sg+=[(p[q],p[q+1],k+1) for q in(1,2,3)]
p=FJ['thumb']; sg+=[(p[0],p[1],0),(p[1],p[2],5),(p[2],p[3],5)]
hd=W[:,hi_]>.4; D=np.array([sd(Q[hd],a,b) for a,b,_ in sg]); hl=np.array([s[2] for s in sg])[D.argmin(0)]; h_i=np.where(hd)[0]; W[h_i]=0; W[h_i,np.where(hl==0,hi_,base+hl-1)]=1
ed={}; 
for q in me.polygons:
    for e in q.edge_keys: ed.setdefault(e,[]).append(q.index)
pr=np.array([x for x in ed.values() if len(x)==2]); A=coo_matrix((np.ones(len(pr)*2),(np.r_[pr[:,0],pr[:,1]],np.r_[pr[:,1],pr[:,0]])),(nf,nf)).tocsr(); A=diags(1/np.asarray(A.sum(1)).ravel())@A
for _ in range(7): W=.45*W+.55*(A@W)
L=W.argmax(1); LN=[('HeadMerged' if names[l]=='HeadMerged' else swap(names[l]) if r else names[l]) for l,r in zip(L,right)]
# ---- shorts: one closed mesh, the waistband is a colour on it
d=np.load('shorts_raw.npz'); sm=bpy.data.meshes.new('Shorts'); sm.from_pydata((d['V']*100).tolist(),[],d['F'].tolist()); S=bpy.data.objects.new('Shorts',sm); sc.collection.objects.link(S)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active=S; S.select_set(True); print(bpy.ops.object.quadriflow_remesh(target_faces=7000,seed=1)); S.data.transform(Matrix.Scale(.01,4))
b=bmesh.new(); b.from_mesh(S.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); zt=max(v.co.z for v in b.verts); zb=zt-.032; bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,zb),plane_no=(0,0,1)); bmesh.ops.dissolve_degenerate(b,edges=b.edges[:],dist=2e-4); b.to_mesh(S.data); b.free()
S.data.materials.clear(); [S.data.materials.append(M[k]) for k in('shorts','waistband')]
for q in S.data.polygons: q.use_smooth=True; q.material_index=int(q.center.z>zb)
zlo=min(v.co.z for v in S.data.vertices)
# ---- hair and eyes: one object each
def join(nm,L_,mats):
    v=np.vstack([x[1] for x in L_]); o_=np.cumsum([0]+[len(x[1]) for x in L_[:-1]]); f=np.vstack([x[2]+k for x,k in zip(L_,o_)]); m=bpy.data.meshes.new(nm); m.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nm,m); sc.collection.objects.link(o); [m.materials.append(x) for x in mats]
    for q in m.polygons: q.use_smooth=True
    return o
H=join('Hair',hairs,[M['hair']]); bpy.context.view_layer.objects.active=H; _d=H.modifiers.new('d','DECIMATE'); _d.ratio=.35; bpy.ops.object.modifier_apply(modifier='d'); ey=[p for p in P if p[0].startswith('Eye')]; E=join('Eyes',ey,[M['eyewhite']])
# ---- muscle map is stored on the skin itself: a named attribute, one number per muscle
UN=sorted(set(LN)); me.materials.clear(); [me.materials.append(M[k]) for k in('mus','headmat')]; at=me.attributes.new('muscle','INT','FACE'); at.data.foreach_set('value',np.array([UN.index(n) for n in LN],np.int32)); B['muscles']=UN
mi=np.array([int(n=='HeadMerged') for n in LN],np.int32); me.polygons.foreach_set('material_index',mi)
# ---- skeleton
ad=bpy.data.armatures.new('Rig'); R=bpy.data.objects.new('Rig',ad); sc.collection.objects.link(R); bpy.context.view_layer.objects.active=R; S.select_set(False); R.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); front=Vector((0,-1,0))
def bone(n,h,t,par=None,con=False,z=front,deform=True):
    e=ad.edit_bones.new(n); e.head=Vector(h); e.tail=Vector(t); e.align_roll(z); e.use_deform=deform
    if par: e.parent=ad.edit_bones[par]; e.use_connect=con
    return e
bone('root',J['pelb'],J['pel']); bone('spine',J['pel'],J['chest'],'root',True); bone('chest',J['chest'],J['nb'],'spine',True); bone('neck',J['nb'],J['hd'],'chest',True); bone('head',J['hd'],J['top'],'neck',True)
pn=None
for s,x in(('L',1),('R',-1)):
    m=lambda p:np.array(p)*[x,1,1]; j=lambda k:J[s+k]
    bone(s+'clav',j('cs'),j('sh'),'chest'); bone(s+'up',j('sh'),j('el'),s+'clav',True); bone(s+'lo',j('el'),j('wr'),s+'up',True); u=j('wr')-j('el')
    for k,(a,c) in enumerate(((.25,.5),(.5,.75),(.75,1.))): bone(s+'tw%d'%(k+1),j('el')+u*a,j('el')+u*c,s+'lo')
    bone(s+'hand',j('wr'),j('mc'),s+'tw3'); 
    ax=m(FJ['little'][1])-m(FJ['index'][1]); fw=m(FJ['middle'][2])-j('wr'); pal=np.cross(ax,fw); pal*=np.sign(-pal[1]); pal/=np.linalg.norm(pal)
    for f in FN:
        p=[m(q) for q in FJ[f]]; par=s+'hand'
        for k in range(3): bone('%s%s%d'%(s,f,k+1),p[k+1],p[k+2],par,k>0,Vector(pal)); par='%s%s%d'%(s,f,k+1)
    p=[m(q) for q in FJ['thumb']]; tz=pal*.95+ax/np.linalg.norm(ax)*.45; par=s+'hand'
    for k in range(3): bone('%sthumb%d'%(s,k+1),p[k],p[k+1],par,k>0,Vector(tz)); par='%sthumb%d'%(s,k+1)
    bone(s+'th',j('hp'),j('kn'),'root'); bone(s+'sn',j('kn'),j('an'),s+'th',True); bone(s+'ft',j('an'),j('to'),s+'sn',True,Vector((0,0,1)))
    bone(s+'hand_ik',j('wr'),j('wr')+[0,-.08,0],deform=False,z=Vector((0,0,1))); bone(s+'foot_ik',j('an'),j('an')+[0,-.1,0],deform=False,z=Vector((0,0,1))); bone(s+'elbow_aim',j('el')+[0,.35,0],j('el')+[0,.42,0],deform=False,z=Vector((0,0,1))); bone(s+'knee_aim',j('kn')+[0,-.45,0],j('kn')+[0,-.52,0],deform=False,z=Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
# ---- weights: solved once on the full skin, then shared with the shorts
for s in 'LR':
    for k in '123': ad.bones[s+'tw'+k].use_deform=False
for o in bpy.context.selected_objects: o.select_set(False)
B.select_set(True); R.select_set(True); bpy.context.view_layer.objects.active=R; print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
gn=[g.name for g in B.vertex_groups]; X=np.zeros((nv,len(gn)))
for v in me.vertices:
    for g in v.groups: X[v.index,g.group]=g.weight
print('unweighted',(X.sum(1)<.01).sum()); np.savez('w.npz',X=X,V=V,gn=gn); GI={g:i for i,g in enumerate(gn)}
if (X.sum(1)<.01).any(): ok=X.sum(1)>=.01; _,q=cKDTree(V[ok]).query(V[~ok]); X[~ok]=X[ok][q]
X/=X.sum(1,keepdims=True)
KM=cKDTree(V); _,mr=KM.query(V*[-1,1,1]); flip=[GI[('R' if g[0]=='L' else 'L')+g[1:]] if g[0] in 'LR' else GI[g] for g in gn]; X=.5*X+.5*X[mr][:,flip]             # left and right weigh the same
for s in 'LR':
    a,c=J[s+'el'],J[s+'wr']; t=((V-a)@(c-a))/((c-a)@(c-a)); nd_=np.array([.10,.40,.67,.94]); lw=X[:,GI[s+'lo']].copy(); T=np.stack([np.interp(t,nd_,np.eye(4)[k]) for k in range(4)],1); X[:,GI[s+'lo']]=lw*T[:,0]
    for k in range(3): X=np.c_[X,lw*T[:,k+1]]; gn.append(s+'tw%d'%(k+1)); GI[gn[-1]]=len(gn)-1
    for k in '123': ad.bones[s+'tw'+k].use_deform=True
def put(o,W_):
    o.vertex_groups.clear(); W_=np.where(W_<np.sort(W_,1)[:,-4][:,None],0,W_); W_/=W_.sum(1,keepdims=True)
    for k,g in enumerate(gn):
        i=np.where(W_[:,k]>.002)[0]
        if len(i):
            vg=o.vertex_groups.new(name=g)
            for q in i: vg.add([int(q)],float(W_[q,k]),'REPLACE')
put(B,X); bod=~np.isin(np.arange(nv),[]) & (np.abs(V[:,0])<.2)&(V[:,2]>.6)&(V[:,2]<1.05)&(X[:,[GI[g] for g in gn if g[1:] in('lo','hand','up','tw1','tw2','tw3') or g[1:-1] in FN+['thumb']]].sum(1)<.3)
sv=np.array([v.co[:] for v in S.data.vertices]); dd,ii=cKDTree(V[bod]).query(sv,k=5); q=1/(dd+.002)**2; q/=q.sum(1,keepdims=True); put(S,(X[bod][ii]*q[...,None]).sum(1))
hid=B.vertex_groups.new(name='under_shorts'); hid.add([int(i) for i in np.where(bod&(V[:,2]>zlo+.012)&(V[:,2]<zt-.012))[0]],1.,'REPLACE')
for o in(H,E): o.vertex_groups.new(name='head').add(list(range(len(o.data.vertices))),1.,'REPLACE')
for o in(B,S,H,E):
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.parent=R
    m=o.modifiers.new('Rig','ARMATURE'); m.object=R; m.use_deform_preserve_volume=o in(B,S)
    if o in(B,S): m=o.modifiers.new('Smooth joints','CORRECTIVE_SMOOTH'); m.factor=.5; m.iterations=6; m.use_only_smooth=False
    if o is B: m=o.modifiers.new('Hide skin under shorts','MASK'); m.vertex_group='under_shorts'; m.invert_vertex_group=True
# ---- simple controls: fist and twist sliders, optional hand and foot targets
pb=R.pose.bones
for b_ in pb: b_.rotation_mode='XYZ'
def slider(b_,n,lo,hi,desc,v=0.): b_[n]=v; b_.id_properties_ui(n).update(min=lo,max=hi,soft_min=lo,soft_max=hi,description=desc)
def drive(dr,b_,n,ex): dr=dr.driver; dr.type='SCRIPTED'; v=dr.variables.new(); v.name='v'; v.targets[0].id=R; v.targets[0].data_path='pose.bones["%s"]["%s"]'%(b_,n); dr.expression=ex
# where the thumb goes in a fist: solved so its tip rests across the curled index and middle fingers
from scipy.optimize import minimize
from mathutils import Euler
def chain(ns,rots):
    T=Matrix.Identity(4); o=[]
    for n,r in zip(ns,rots): L=ad.bones[n].matrix_local; T=T@L@Euler(r,'XYZ').to_matrix().to_4x4()@L.inverted(); o.append((np.array((T@ad.bones[n].head_local)[:]),np.array((T@ad.bones[n].tail_local)[:])))
    return o
rd=math.radians; CF={f:chain(['L%s%d'%(f,k) for k in(1,2,3)],[(rd(a),0,0) for a in(78,98,62)]) for f in('index','middle')}; Bx=ad.bones['Lindex1']; zp=np.array(Bx.matrix_local.to_3x3().col[2][:]); wr_=J['Lwr']; mid=lambda q:(q[0]+q[1])/2
out_=mid(CF['middle'][1])-(CF['middle'][0][0]+wr_)/2; out_/=np.linalg.norm(out_); tgt=mid(CF['middle'][1])+out_*.0125; tj=mid(CF['index'][1])+out_*.013
def cost(r):
    c=chain(['Lthumb1','Lthumb2','Lthumb3'],[(r[0],r[1],r[2]),(r[3],0,0),(r[4],0,0)]); tip,jn=c[2][1],c[2][0]; e=np.linalg.norm(tip-tgt)**2+.6*np.linalg.norm(jn-tj)**2+2e-6*np.sum(np.array(r)**2)
    for f in CF:
        for p,q in CF[f]:
            for t in(tip,jn,(tip+jn)/2): u=np.clip((t-p)@(q-p)/((q-p)@(q-p)),0,1); e+=4*max(0,.0122-np.linalg.norm(t-p-u*(q-p)))**2
    return e*1e4
from scipy.optimize import differential_evolution
TH=differential_evolution(cost,[(-1.7,1.7),(-1.6,1.6),(-1.6,1.6),(-.1,1.45),(-.1,1.5)],seed=2,maxiter=160,popsize=14,tol=1e-6); _c=chain(['Lthumb1','Lthumb2','Lthumb3'],[TH.x[:3],(TH.x[3],0,0),(TH.x[4],0,0)]); print('tip off by mm',np.linalg.norm(_c[2][1]-tgt)*1000,'joint off by mm',np.linalg.norm(_c[2][0]-tj)*1000,[np.round(1000*np.linalg.norm(q-p)) for p,q in _c]); print('thumb gap mm',round(10*TH.fun**.5,1),TH.x.round(2)); TH=TH.x
for s in 'LR':
    slider(pb[s+'hand'],'fist',0.,1.,'0 open, 1 closed fist'); slider(pb[s+'lo'],'twist',-160.,160.,'forearm twist in degrees'); slider(pb[s+'hand'],'use_target',0.,1.,'arm follows the hand target'); slider(pb[s+'ft'],'use_target',0.,1.,'leg follows the foot target')
    for f in FN:
        for k,a in enumerate((78,98,62)): drive(pb['%s%s%d'%(s,f,k+1)].driver_add('rotation_euler',0),s+'hand','fist','v*%.4f'%math.radians(a))
    for ch,k,a in((0,1,TH[0]),(1,1,TH[1]),(2,1,TH[2]),(0,2,TH[3]),(0,3,TH[4])): drive(pb['%sthumb%d'%(s,k)].driver_add('rotation_euler',ch),s+'hand','fist','v*%.4f'%(a*(-1 if s=='R' and ch in(1,2) else 1)))
    for k,a in enumerate((.33,.67,1.)): drive(pb['%stw%d'%(s,k+1)].driver_add('rotation_euler',1),s+'lo','twist','v*%.5f'%math.radians(a))
    for b_,t,p,own in((s+'lo',s+'hand_ik',s+'elbow_aim',s+'hand'),(s+'sn',s+'foot_ik',s+'knee_aim',s+'ft')):
        c=pb[b_].constraints.new('IK'); c.target=R; c.subtarget=t; c.pole_target=R; c.pole_subtarget=p; c.chain_count=2; c.pole_angle=math.radians(-90); c.influence=0.; drive(c.driver_add('influence'),own,'use_target','v')
# which way elbows and knees bend: tested by moving the target, keeping the angle that points the joint at its aim
for s in 'LR':
    for own,t,p,b_,mv in((s+'hand',s+'hand_ik',s+'elbow_aim',s+'lo',(0,-.12,.2)),(s+'ft',s+'foot_ik',s+'knee_aim',s+'sn',(0,-.05,.25))):
        c=pb[b_].constraints[0]; pb[own]['use_target']=1.; m=pb[t].matrix.copy(); m.translation+=Vector(mv); pb[t].matrix=m; best=None
        for g in range(-180,180,10):
            c.pole_angle=math.radians(g); R.update_tag(); bpy.context.view_layer.update(); a=pb[pb[b_].parent.name].head; e=pb[b_].head; w=pb[b_].tail; ax_=(w-a).normalized(); f=lambda v:(v-ax_*v.dot(ax_)).normalized(); sc_=f(e-a).dot(f(pb[p].head-a))
            if best is None or sc_>best[0]: best=(sc_,g)
        c.pole_angle=math.radians(best[1]); pb[own]['use_target']=0.; pb[t].matrix_basis.identity(); R.update_tag(); bpy.context.view_layer.update(); print(b_,'aim match',round(best[0],3),'angle',best[1])
R.show_in_front=True; ad.display_type='STICK'
for x in(bpy.data.meshes,bpy.data.materials): [x.remove(i) for i in list(x) if i.users==0]
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True); print('faces',nf,len(S.data.polygons),len(H.data.polygons),'muscles',len(UN),'bones',len(ad.bones))
