# wrist curl on the rig: pose8.setup() keys an action, pose8.mats(frame) returns skinning matrices, skin() deforms the full mesh (dual quaternions)
import bpy,os,math,numpy as np
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__)); N=36; FPS=12
def rx(ax,a): return np.array(Matrix.Rotation(a,3,Vector(ax)))
def align(a,b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def curl(t):                         # t in 0..1: slow lift, squeeze, slower lower. degrees of wrist flexion
    k=[(0,-36),(.04,-36),(.37,45),(.42,48),(.51,46),(.95,-36),(1,-36)]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return x+(y-x)*u
def targets(t,rest):
    w=curl(t); ef=max(0,(w+34)/82); R={}
    R['spine']=rx((1,0,0),math.radians(13+1.0*ef)); R['chest']=R['spine']@rx((1,0,0),math.radians(5+1.5*ef))
    R['neck']=rx((0,0,1),math.radians(16))@rx((1,0,0),math.radians(16+2*ef)); R['head']=rx((0,0,1),math.radians(34))@rx((1,0,0),math.radians(3+5*ef))
    for S,s in(('.L',1),('.R',-1)):
        R['clavicle'+S]=R['chest']@rx((0,1,0),math.radians(-s*(2+3*ef)))
        ua=rest['upper_arm'+S]; fa=rest['forearm'+S]; hd=rest['hand'+S]
        dU=np.array([s*.24,-.60,-.76]); dF=np.array([s*.06,-1,.02+.02*ef]); dU/=np.linalg.norm(dU); dF/=np.linalg.norm(dF); RU=align(ua,dU)@rx((0,0,1),0); R['upper_arm'+S]=RU
        R0=align(RU@fa,dF)@RU; side=np.cross(dF,(0,0,-1.)); side/=np.linalg.norm(side); up=np.cross(side,dF)   # palm-up frame
        M0=rest['M'+S]                   # columns: thumb, fingers, back of hand
        flat=np.stack([s*np.cross(dF,-up)/1,dF,-up],1) if False else np.stack([s*np.array([1,0,0])-dF*(s*dF[0]),dF,np.array([0,0,-1.])+dF*dF[2]],1); flat/=np.linalg.norm(flat,axis=0)
        RH0=flat@M0.T; tw=RH0@R0.T; q=Matrix(tw.tolist()).to_quaternion(); a=2*math.atan2(np.dot(q[1:],dF),q[0]); a=(a+math.pi)%(2*math.pi)-math.pi
        R['forearm'+S]=rx(dF,a*.30)@R0; R['forearm_twist'+S]=rx(dF,a*.78)@R0
        ax=flat[:,0]*s; R['hand'+S]=rx(ax,math.radians(-w))@RH0
    return R
class Rig:
    def __init__(s):
        bpy.ops.wm.open_mainfile(filepath=HERE+'/body8.blend'); s.rg=bpy.data.objects['Rig']; s.o=bpy.data.objects['Body']; z=np.load(HERE+'/body8.npz'); w=np.load(HERE+'/weights8.npz'); s.names=list(w['names']); s.lab=z['lab']; s.V=z['V'].astype(float); s.W=w['W'].astype(float)
        s.rest={b.name:np.array((b.tail_local-b.head_local).normalized()) for b in s.rg.data.bones}; s.rest['M.L']=z['ML']; s.rest['M.R']=z['MR']; s.M0={b.name:np.array(b.matrix_local) for b in s.rg.data.bones}; s.par={b.name:b.parent.name if b.parent else None for b in s.rg.data.bones}; s.head={b.name:np.array(b.head_local) for b in s.rg.data.bones}
        m=s.o.data; m.calc_loop_triangles(); F=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',F); s.F=F.reshape(-1,3); s.canon=z['canon']; s.fix(); s.soft()
    def fix(s):                          # firm up weights: hands rigid, head rigid, twist spread down the forearm, torso stays put
        n=s.names; W=s.W; ix=n.index; ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
        for S in('.L','.R'):
            e,w=s.head['forearm'+S],s.head['hand'+S]; d=w-e; L=np.linalg.norm(d); d=d/L; u=(s.V-e)@d; r=np.linalg.norm(s.V-e-u[:,None]*d,axis=1); sg=1 if S=='.L' else -1
            fz=(s.V[:,0]*sg>.12)&(u>-.03)&((r<.10)|(u>L*.9)); lam=s.lab%100; fz&=~np.isin(lam,[3,4,5,6,11,12,13,14]) | (u>L*.5)
            a=ss((u+.035)/.075); b=ss((u-.15*L)/(.70*L)); h=ss((u-L+.022)/.040); X=np.zeros((len(u),len(n))); X[:,ix('hand'+S)]=h; X[:,ix('forearm_twist'+S)]=(1-h)*b*a; X[:,ix('forearm'+S)]=(1-h)*(1-b)*a; X[:,ix('upper_arm'+S)]=(1-a)
            W[fz]=X[fz]
        # rib cage is one solid piece: arms may only pull the outer edge of the pecs, lats and traps
        x=s.V[:,0]; z=s.V[:,2]; ax=np.abs(x); zz=(z<1.60); e0=s.head['upper_arm.L']; top=ss((z-(e0[2]-.02))/.09)
        g_=ss((ax-(.118-.010*top))/.070); cl=ss((ax-.040)/.08); lost=np.zeros(len(ax))
        for S,sg in(('.L',1),('.R',-1)):
            i=ix('upper_arm'+S); n0=W[:,i].copy(); W[:,i]*=g_*(x*sg>0); lost+=n0-W[:,i]; i=ix('clavicle'+S); n0=W[:,i].copy(); W[:,i]*=cl; lost+=n0-W[:,i]
        W[:,ix('chest')]+=lost; sp=ss((z-1.05)/.26); low=z<1.50; t_=W[:,ix('chest')]+W[:,ix('spine')]; W[:,ix('chest')]=np.where(low,t_*sp,W[:,ix('chest')]); W[:,ix('spine')]=np.where(low,t_*(1-sp),W[:,ix('spine')])
        out=ss((ax-.180)/.035)*(1-top*.55)*zz            # clear of the ribs = belongs to the arm
        for S,sg in(('.L',1),('.R',-1)):
            q=out*(x*sg>0); b=[ix(k) for k in('chest','spine','neck','head','clavicle'+S)]; mv=(W[:,b]*q[:,None]).sum(1); W[:,b]*=(1-q)[:,None]; W[:,ix('upper_arm'+S)]+=mv
        hz=ss((s.V[:,2]-1.575)/.045); X=np.zeros_like(W); X[:,ix('head')]=1; W[:]=W*(1-hz[:,None])+X*hz[:,None]; W/=W.sum(1,keepdims=True)
    def adj(s):
        from scipy.sparse import coo_matrix,diags
        F=s.F; i=np.r_[F[:,0],F[:,1],F[:,2]]; j=np.r_[F[:,1],F[:,2],F[:,0]]; n=len(s.V); A=coo_matrix((np.ones(len(i)),(i,j)),(n,n)).tocsr(); A=A+A.T; A.data[:]=1; return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    def soft(s):                         # spread the weights over the surface so nothing ripples
        s.A=s.adj(); lam=s.lab%100; keep=np.isin(lam,[18,19,20,21,22,23])[:,None]; W0=s.W.copy()
        for _ in range(70): s.W=.35*s.W+.65*(s.A@s.W); s.W=np.where(keep,W0,s.W)
        s.W/=s.W.sum(1,keepdims=True)
    def world(s,t):
        R=targets(t,s.rest); P={}; out={}
        for n in s.names:
            p=s.par[n]; h=s.head[n]; P[n]=h if p is None else R[p]@(h-s.head[p])+P[p]; M=np.eye(4); M[:3,:3]=R[n]; M[:3,3]=P[n]-R[n]@h; out[n]=M
        return out
    def key(s):
        sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=N; act=None
        for f in range(1,N+2):
            sc.frame_set(f); D=s.world((f-1)/N)
            for n in s.names:
                pb=s.rg.pose.bones[n]; pb.rotation_mode='QUATERNION'; pb.matrix=Matrix((D[n]@s.M0[n]).tolist()); bpy.context.view_layer.update(); pb.keyframe_insert('rotation_quaternion',frame=f); pb.keyframe_insert('location',frame=f)
        s.rg.animation_data.action.name='WristCurl'
    def mats(s,f): bpy.context.scene.frame_set(f); return {n:np.array(s.rg.pose.bones[n].matrix)@np.linalg.inv(s.M0[n]) for n in s.names}
    def skin(s,D,V=None,W=None):
        V=s.V if V is None else V; W=s.W if W is None else W; Q=np.zeros((len(s.names),8))
        for i,n in enumerate(s.names):
            m=Matrix(D[n].tolist()); q=m.to_quaternion(); q0=np.array(q); 
            if i and q0@Q[0,:4]<0: q0=-q0
            t=np.array(m.translation); a=np.r_[0,t]; w1,v1=a[0],a[1:]; w2,v2=q0[0],q0[1:]; Q[i,:4]=q0; Q[i,4:]=.5*np.r_[-(v1@v2),w2*v1+np.cross(v1,v2)]
        par=[max(0,s.names.index(s.par[n])) if s.par[n] else 0 for n in s.names]
        for i in range(1,len(Q)):
            if Q[i,:4]@Q[par[i],:4]<0: Q[i]*=-1
        b=W@Q; l=np.linalg.norm(b[:,:4],axis=1,keepdims=True); b/=l; w,v,dw,dv=b[:,:1],b[:,1:4],b[:,4:5],b[:,5:]
        return V+2*np.cross(v,np.cross(v,V)+w*V)+2*(w*dv-dw*v+np.cross(v,dv))
