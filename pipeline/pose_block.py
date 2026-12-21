if globals().get('POSE'):
    import numpy as np
    from mathutils import Matrix, Vector
    dgp=bpy.context.evaluated_depsgraph_get()
    def bpts(name):
        for ob in bpy.data.objects:
            if ob.type=='MESH' and ob.get('name',ob.name)==name:
                M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); return co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    def zmax(n): P=bpts(n); return P[P[:,2].argmax()]
    def zmin(n): P=bpts(n); return P[P[:,2].argmin()]
    J={}
    for S,s in (('Left','L'),('Right','R')):
        sh=zmax(S+' humerus').copy(); sh[2]-=0.03; sh[0]-=0.008*(1 if s=='L' else -1)
        el=zmin(S+' humerus').copy(); el[2]+=0.01
        wr=(zmin(S+' radius')+zmin(S+' ulna'))/2; wr[2]+=0.01
        mc=zmin(S+' third metacarpal bone'); ht=wr+(mc-wr)*2.4
        hp=zmax(S+' femur').copy(); hp[0]-=0.02*(1 if s=='L' else -1); hp[2]-=0.03
        kn=zmin(S+' femur').copy(); kn[2]+=0.02
        an=bpts(S+' talus').mean(0); to=zmin(S+' third metatarsal bone')
        cl=bpts(S+' clavicle'); cs=cl[np.abs(cl[:,0]).argmin()]
        J.update({s+'sh':sh,s+'el':el,s+'wr':wr,s+'ht':ht,s+'hp':hp,s+'kn':kn,s+'an':an,s+'to':to,s+'cs':cs})
    J['pel']=bpts('Fifth lumbar vertebra').mean(0); J['pelb']=np.array([0,J['pel'][1],J['Lhp'][2]-0.02])
    J['chest']=(bpts('First thoracic vertebra').mean(0)*0.45+J['pel']*0.55)
    J['nb']=bpts('First thoracic vertebra').mean(0); J['hd']=bpts('Atlas').mean(0); J['top']=J['hd']+np.array([0,0,0.2])
    # bones: name:(parent,head,tail)
    B={'root':(None,'pelb','pel'),'spine':('root','pel','chest'),'chest':('spine','chest','nb'),'neck':('chest','nb','hd'),'head':('neck','hd','top')}
    for s in 'LR':
        B.update({s+'clav':('chest',s+'cs',s+'sh'),s+'up':(s+'clav',s+'sh',s+'el'),s+'lo':(s+'up',s+'el',s+'wr'),s+'hand':(s+'lo',s+'wr',s+'ht'),
                  s+'th':('root',s+'hp',s+'kn'),s+'sn':(s+'th',s+'kn',s+'an'),s+'ft':(s+'sn',s+'an',s+'to')})
    names=list(B)
    P=POSE
    def rot(lst):
        R=Matrix.Identity(3)
        for ax,deg in lst: R=Matrix.Rotation(math.radians(deg),3,ax.upper())@R
        return R
    T={}
    def tf(b):
        if b in T: return T[b]
        par,h,_=B[b]; j=Vector(J[h])
        R=rot(P.get(b,[])).to_4x4()
        L=Matrix.Translation(j)@R@Matrix.Translation(-j)
        T[b]=(tf(par)@L) if par else (Matrix.Translation(Vector(P.get('_move',(0,0,0))))@L)
        return T[b]
    for b in names: tf(b)
    TM=np.array([np.array(T[b]) for b in names])
    side={b:(1 if b.startswith('L') else (-1 if b.startswith('R') else 0)) for b in names}
    segA=np.array([J[B[b][1]] for b in names]); segB=np.array([J[B[b][2]] for b in names])
    tau=POSE.get('_tau',0.018)
    cand_center=[i for i,b in enumerate(names) if side[b]==0]
    def weights(V,force=None):
        if force is not None:
            Wt=np.zeros((len(V),len(names))); Wt[:,names.index(force)]=1; return Wt
        D=np.full((len(V),len(names)),9.0)
        for i,b in enumerate(names):
            a=segA[i]; ab=segB[i]-a; t=np.clip(((V-a)@ab)/(ab@ab),0,1); D[:,i]=np.linalg.norm(V-(a+t[:,None]*ab),axis=1)
            if side[b]==1: D[V[:,0]<-0.015,i]=9
            if side[b]==-1: D[V[:,0]>0.015,i]=9
        dm=D.min(1,keepdims=True); Wt=np.exp(-((D-dm)/tau)**2); Wt/=Wt.sum(1,keepdims=True); return Wt
    n_=0
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        ev=ob.evaluated_get(dgp); me=bpy.data.meshes.new_from_object(ev)
        mw=np.array(ob.matrix_world); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); V=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        if len(V)==0: continue
        nm=str(ob.get('name',ob.name))
        Wt=weights(V,'head' if nm.startswith('Hair') else None)
        Vh=np.c_[V,np.ones(len(V))]
        out=np.zeros_like(V)
        for i in np.where(Wt.max(0)>1e-4)[0]:
            out+=Wt[:,i:i+1]*(Vh@TM[i].T)[:,:3]
        me.vertices.foreach_set('co',out.ravel()); me.update()
        ob.modifiers.clear(); ob.data=me; ob.matrix_world=Matrix.Identity(4); n_+=1
    print('posed objects',n_)
