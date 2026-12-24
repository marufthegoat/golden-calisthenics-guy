# v7 upper body as one 3D mesh: v7 proportions, tapered face, nose, longer forearms, real grip hand. -> body8.blend (Body + Rig), body8.npz (labels)
import bpy,mathutils,bmesh,numpy as np,math
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='model_A.blend'); sc=bpy.context.scene; fo=bpy.data.objects['Skin']; me=fo.data
def arr(m,k,n,d=3): a=np.empty(n*d,np.float32); getattr(m,k).foreach_get('co' if k=='vertices' else k,a); return a.reshape(-1,d).astype(float)
V=arr(me,'vertices',len(me.vertices)); idv=np.empty(len(V),np.float32); me.attributes['idv'].data.foreach_get('value',idv); idv=np.round(idv).astype(int); bg=idv%100
me.calc_loop_triangles(); F=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3)
C_=np.empty(len(V)*3,np.float32); me.attributes['cn'].data.foreach_get('vector',C_); V00=C_.reshape(-1,3).astype(float)
from scipy.sparse import coo_matrix,diags
_i=np.r_[F[:,0],F[:,1],F[:,2]]; _j=np.r_[F[:,1],F[:,2],F[:,0]]; _A=coo_matrix((np.ones(len(_i)),(_i,_j)),(len(V),)*2).tocsr(); _A=_A+_A.T; _A.data[:]=1; _A=diags(1/np.maximum(np.asarray(_A.sum(1)).ravel(),1))@_A; _D=V00-V
for _ in range(40): _D=.3*_D+.7*(_A@_D)
V00=V+_D
G=['none','neck','head','trap','scap','lat','pec','delt','bi','tri','fore','abs','obl','quad','ham','knee','calf','shin','hand','f1','f2','f3','f4','thumb','foot','toeB','toes','ear','toeC']; I={g:i for i,g in enumerate(G)}
KZ=np.array([-.1,0,.45,.9,1.20,1.47,1.95]); FZ=np.array([-.109,0,.500,.985,1.292,1.560,1.560+.48*.93]); fz=lambda z:np.interp(z,KZ,FZ); W3=lambda p:np.stack([np.asarray(p)[...,0]*.94,np.asarray(p)[...,1]*.96,fz(np.asarray(p)[...,2])],-1)
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# --- face: cheekbone to chin taper, longer chin, brow, nose; slimmer neck
hd=(np.isin(bg,[I['head'],I['ear']])&(V[:,2]>1.49))|((V[:,2]>1.56)); z=V[:,2]; x=V[:,0]; y=V[:,1]
t=ss((1.592-z)/.088)*(y<.03)*(hd); k=1-.40*t*ss((.05-y)/.10); V[:,0]=np.where(hd,x*k,x); V[:,2]-=np.where(hd,.013*ss((1.545-z)/.045)*ss((-.02-y)/.05),0)
nk=(bg==I['neck'])|((~hd)&(z>1.47)); s=ss((z-1.462)/.05)*(1-ss((z-1.520)/.045))*((nk)|(z>1.47))*(z<1.60)*(np.abs(x)<.13)*np.where(hd&(y<0),0,1); V[:,0]*=1-.20*s
def bump(c,r,d,w=1): q=np.exp(-(((V-np.array(c))/np.array(r))**2).sum(1)); V[:]+=q[:,None]*np.array(d)*hd[:,None]*w
bump((0,-.112,1.562),(.0085,.03,.011),(0,-.020,0)); bump((0,-.112,1.580),(.0075,.03,.013),(0,-.011,0)); bump((0,-.11,1.596),(.012,.03,.007),(0,.004,0)); bump((0,-.106,1.541),(.016,.03,.005),(0,-.005,0)); bump((0,-.106,1.529),(.014,.03,.005),(0,-.004,0)); bump((0,-.103,1.500),(.014,.03,.012),(0,-.008,0))
for sg in(1,-1): bump((sg*.034,-.100,1.583),(.018,.03,.008),(0,.006,0)); bump((sg*.032,-.105,1.606),(.026,.03,.007),(0,-.006,0))
V=W3(V); El0=np.array([.37916,.030,1.20323]); Wr0=np.array([.51755,-.046,1.09612]); arm=np.isin(bg,[I[k] for k in('fore','hand','f1','f2','f3','f4','thumb')])
E,Wr={}, {}
for s in(1,-1):
    e=W3(El0*[s,1,1]); w=W3(Wr0*[s,1,1]); d=(w-e)/np.linalg.norm(w-e); Lf=np.linalg.norm(w-e); m=(V[:,0]*s>.13)&(V[:,2]<1.45)&(V[:,2]>.7)&(np.abs(V[:,0])>.17*0+.13); r=V-e; u=r@d; m&=(np.linalg.norm(r-u[:,None]*d,axis=1)<.085); g=ss(u/.05)*m
    V+=(g*(.22*np.clip(u,0,None)))[:,None]*d; r=V-e; u2=r@d; L2=Lf*1.22; rr=r-u2[:,None]*d; V+=rr*(g*(.12-.24*ss((u2-.48*L2)/(.50*L2))))[:,None]; E[s]=e; Wr[s]=w+d*(.22*Lf)
bm=bmesh.new(); 
keep=V[:,2]>fz(.925)-.0; 
H=np.load('hand8.npz'); hv=[];hf=[];hl=[]; HF={}
for s in(1,-1):
    e,w=E[s],Wr[s]; d=(w-e)/np.linalg.norm(w-e); r=V-w; cut=(V[:,0]*s>.13)&(V[:,2]<e[2])&((r@d)>-.012); keep&=~cut
    keep|=(V[:,0]*s>.15)&(V[:,2]<1.2)&(V[:,2]>.8)&~cut&(np.linalg.norm(r-(r@d)[:,None]*d,axis=1)<.080)&~np.isin(bg,[I[k] for k in('quad','ham','obl','abs','lat','knee')])
    a=math.radians(38); n=np.array([s*math.cos(a),-math.sin(a),0]); n-=d*(n@d); n/=np.linalg.norm(n); x_=np.cross(d,n); x_=x_*s if True else x_
    if x_[1]>0: x_=-x_
    M=np.stack([x_,d,n],1); HF[s]=(w,M); hv.append(H['V']*1.04@M.T+w); hf.append(H['F'] if np.linalg.det(M)>0 else H['F'][:,::-1]); hl.append(H['lab'])
# body part, holes closed, joined with the hands, one remesh
mp=-np.ones(len(V),int); mp[keep]=np.arange(keep.sum()); f=F[keep[F].all(1)]; b=bpy.data.meshes.new('b'); b.from_pydata(V[keep].tolist(),[],mp[f].tolist()); bm=bmesh.new(); bm.from_mesh(b)
for q,h in zip(hv,hf):
    o=len(bm.verts); vs=[bm.verts.new(p) for p in q]; 
    for t in h:
        try: bm.faces.new([vs[i] for i in t])
        except ValueError: pass
bm.normal_update(); be={e for e in bm.edges if e.is_boundary}; nl=0
while be:                                  # cap every open ring with its own fan
    e=be.pop(); st=e.link_loops[0]; ring=[st.vert]; cur=st.link_loop_next.vert; a0=st.vert
    while cur is not a0 and len(ring)<20000:
        ring.append(cur); nx=[q for q in cur.link_edges if q in be]
        if not nx: break
        be.discard(nx[0]); cur=nx[0].other_vert(cur)
    ce=bm.verts.new(sum((v.co for v in ring),mathutils.Vector())/len(ring)); nl+=1; print('ring',len(ring),tuple(round(c,2) for c in ce.co)) if len(ring)>30 else 0
    for i in range(len(ring)):
        try: bm.faces.new((ring[(i+1)%len(ring)],ring[i],ce))
        except ValueError: pass
left=sum(e.is_boundary for e in bm.edges); print('open edges left',left)
# plug under the waist cut so the volume is closed, small overlap plugs at the wrists
np.savez('/tmp/pre.npz',V=V,F=F,keep=keep); bm.to_mesh(b); bm.free(); o=bpy.data.objects.new('Body',b); sc.collection.objects.link(o)
def md(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,v) for a,v in k.items()]
def bake(o):
    bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=m; return m
md(o,'REMESH',mode='VOXEL',voxel_size=.0025); m=bake(o); B=arr(m,'vertices',len(m.vertices)); print('remeshed',len(B))
KP=np.r_[V[keep],*hv]; KL=np.r_[idv[keep],*[np.where(l==0,I['fore'],np.where(l==1,I['hand'],np.array([0,0,23,19,20,21,22])[l]))+(0 if s>0 else 100) for l,s in zip(hl,(1,-1))]]
KC=np.r_[V00[keep],np.zeros((sum(len(q) for q in hv),3))]; di,ii=cKDTree(KP).query(B,k=6); lab=KL[ii[:,0]]; wi=1/(di+2e-4); wi/=wi.sum(1,keepdims=True); canon=(KC[ii]*wi[...,None]).sum(1)
# blend the wrist seam, keep hands and face crisp
sm=np.zeros(len(B))
for s in(1,-1): w,M=HF[s]; u=(B-w)@M[:,1]; sm=np.maximum(sm,np.exp(-((u+.020)/.034)**2)*(np.linalg.norm(B-w,axis=1)<.12))
g=o.vertex_groups.new(name='seam'); [g.add([int(i)],float(sm[i]),'REPLACE') for i in np.where(sm>.02)[0]]; md(o,'SMOOTH',factor=.6,iterations=110,vertex_group='seam'); md(o,'SMOOTH',factor=.5,iterations=3); m=bake(o); B=arr(m,'vertices',len(m.vertices)); o.vertex_groups.clear()
a=m.attributes.new('idv','FLOAT','POINT'); a.data.foreach_set('value',lab.astype(np.float32)); me2=m
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
# --- armature
ad=bpy.data.armatures.new('Rig'); rg=bpy.data.objects.new('Rig',ad); sc.collection.objects.link(rg); bpy.context.view_layer.objects.active=rg; rg.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
P=lambda x,y,z:W3((x,y,z)); BN={'spine':(P(0,.02,.94),P(0,.02,1.22),None),'chest':(P(0,.02,1.22),P(0,.025,1.46),'spine'),'neck':(P(0,.03,1.46),P(0,.025,1.535),'chest'),'head':(P(0,.025,1.535),P(0,.0,1.75),'neck')}
for s,S in((1,'.L'),(-1,'.R')):
    sh=P(s*.172,.012,1.405); e,w=E[s],Wr[s]; md_=e*.5+w*.5; hw,M=HF[s]
    BN['clavicle'+S]=(P(s*.02,-.005,1.435),sh,'chest'); BN['upper_arm'+S]=(sh,e,'clavicle'+S); BN['forearm'+S]=(e,md_,'upper_arm'+S); BN['forearm_twist'+S]=(md_,w,'forearm'+S); BN['hand'+S]=(w,w+M[:,1]*.09,'forearm_twist'+S)
for n,(h,t,p) in BN.items(): q=ad.edit_bones.new(n); q.head=h; q.tail=t; q.parent=ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); np.savez('body8.npz',lab=lab,V=B,canon=canon,**{'M'+('L' if s>0 else 'R'):HF[s][1] for s in(1,-1)}); 
# light copy for weighting
lo=bpy.data.objects.new('BodyLow',m.copy()); sc.collection.objects.link(lo); md(lo,'DECIMATE',ratio=.05); bake(lo); print('low',len(lo.data.vertices)); bpy.ops.wm.save_as_mainfile(filepath='body8.blend'.join([__import__('os').getcwd()+'/','']))
from prev import prev
m.calc_loop_triangles(); F=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3); np.savez('/tmp/b8.npz',V=B,F=F)
