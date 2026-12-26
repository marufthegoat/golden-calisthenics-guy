import bpy, sys, math, time, mathutils
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=args[0] if args else 'r1.png'
VIEW=args[1] if len(args)>1 else 'front'
USE_SHELL=False
_AZL=math.radians(globals()['CAM']['az'] if globals().get('CAM') else {'side':90,'34':35}.get(VIEW,0))
def rotL(v):
    x,y,z=v; c,s_=math.cos(_AZL),math.sin(_AZL); return (x*c-y*s_, x*s_+y*c, z)
t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/yt/ecorche_src/ecorche/model/ecorche.glb')
print('import',time.time()-t)
sc=bpy.context.scene
def hexc(h,a=1): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))+(a,)
def lin(c): return tuple(((x/12.92) if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c[:3])+(1,)
def toon(name,cols,interp='CONSTANT'):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    g=nt.nodes.new('ShaderNodeNewGeometry'); dp=nt.nodes.new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'
    dp.inputs[1].default_value=mathutils.Vector(rotL((0.45 if VIEW=='back' else -0.45,0.55 if VIEW=='back' else -0.55,0.70))).normalized()  # light from upper-left-front (Z up after import)
    cr=nt.nodes.new('ShaderNodeValToRGB'); r=cr.color_ramp; r.interpolation=interp
    POS=globals().get('RAMPPOS') if len(cols)>4 else None
    if POS:
        r.elements[0].position=POS[0]; r.elements[0].color=lin(hexc(cols[0]))
        r.elements[1].position=POS[1]; r.elements[1].color=lin(hexc(cols[1]))
        for p_,c_ in zip(POS[2:],cols[2:]): e=r.elements.new(p_); e.color=lin(hexc(c_))
    else:
        r.elements[0].position=0.0; r.elements[0].color=lin(hexc(cols[0]))
        r.elements[1].position=0.18; r.elements[1].color=lin(hexc(cols[1]))
        e=r.elements.new(0.45); e.color=lin(hexc(cols[2]))
        e=r.elements.new(0.86); e.color=lin(hexc(cols[3]))
    nt.links.new(g.outputs['Normal'],dp.inputs[0]); nt.links.new(dp.outputs['Value'],cr.inputs[0])
    src=cr.outputs['Color']
    if globals().get('BACKLIGHT'):
        d2=nt.nodes.new('ShaderNodeVectorMath'); d2.operation='DOT_PRODUCT'
        d2.inputs[1].default_value=mathutils.Vector(rotL(BACKLIGHT[0])).normalized()
        nt.links.new(g.outputs['Normal'],d2.inputs[0])
        r2=nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.interpolation='CONSTANT'
        r2.color_ramp.elements[0].color=(0,0,0,1); r2.color_ramp.elements[1].position=BACKLIGHT[1]; r2.color_ramp.elements[1].color=lin(hexc(BACKLIGHT[2]))
        nt.links.new(d2.outputs['Value'],r2.inputs[0])
        a2=nt.nodes.new('ShaderNodeMix'); a2.data_type='RGBA'; a2.blend_type='ADD'; a2.inputs['Factor'].default_value=1.0
        nt.links.new(cr.outputs['Color'],a2.inputs['A']); nt.links.new(r2.outputs['Color'],a2.inputs['B']); src=a2.outputs['Result']
    if globals().get('RIM'):
        lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.35
        rr=nt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.interpolation='CONSTANT'
        rr.color_ramp.elements[0].color=(0,0,0,1); rr.color_ramp.elements[1].position=0.55; rr.color_ramp.elements[1].color=lin(hexc(RIM))
        ad=nt.nodes.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs['Factor'].default_value=1.0
        nt.links.new(lw.outputs['Facing'],rr.inputs[0])
        nt.links.new(src,ad.inputs['A']); nt.links.new(rr.outputs['Color'],ad.inputs['B'])
        nt.links.new(ad.outputs['Result'],em.inputs['Color'])
    else:
        nt.links.new(src,em.inputs['Color'])
    nt.links.new(em.outputs[0],o.inputs[0])
    return m

if globals().get('PROP'):
    import numpy as np
    def bump(z,c,h): t=np.clip(np.abs(z-c)/h,0,1); return 0.5*(1+np.cos(np.pi*t))
    ARMK=['arm','brach','biceps','triceps','carpi','digit','pollicis','hand','finger','radius','ulna','humerus','anconeus','supinator','pronator','palmaris','lumbrical','interosse','metacarp','phalan','carpal','scaphoid','lunate','triquetr','pisiform','trapezium','trapezoid','capitate','hamate','thenar','retinaculum','opponens','coracobrachialis','deltoid','wrist']
    KEEPN=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','omohyoid','sternohyoid','sternothyroid','vertebra','atlas','axis']
    SH,WA,HI,HS=PROP[:4]; HC=PROP[4] if len(PROP)>4 else 0.87; LAT=PROP[5] if len(PROP)>5 else 0.0; WC=PROP[6] if len(PROP)>6 else 1.03
    if globals().get('ARMX'):
        def _bp(n):
            for o in bpy.data.objects:
                if o.type=='MESH' and o.get('name',o.name)==n:
                    M=np.array(o.matrix_world); c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        AJ={}
        for S in ('Left','Right'):
            hu=_bp(S+' humerus'); el=hu[hu[:,2].argmin()].copy(); el[2]+=0.01
            ra=_bp(S+' radius'); ul=_bp(S+' ulna'); wr=(ra[ra[:,2].argmin()]+ul[ul[:,2].argmin()])/2; wr[2]+=0.01
            AJ[1 if S=='Left' else -1]=(el,wr)
        def isarm(nm,w):
            cx=w[:,0].mean(); cz=w[:,2].mean()
            return any(k in nm for k in ARMK) and abs(cx)>0.155 and 0.6<cz<1.46
    seen=set()
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        if ob.data.users>1 or ob.data.name in seen: ob.data=ob.data.copy()
        seen.add(ob.data.name)
        nm=str(ob.get('name',ob.name)).lower()
        M=np.array(ob.matrix_world); Mi=np.linalg.inv(M)
        co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        w=co@M[:3,:3].T+M[:3,3]
        P=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]; czc=sum(p.z for p in P)/8
        x,y,z=w[:,0],w[:,1],w[:,2]
        if czc>1.47 and not any(k in nm for k in KEEPN):
            piv=np.array([0.0,-0.01,1.50]); w=(w-piv)*HS+piv
        else:
            s=1+SH*bump(z,1.38,0.13)
            if not any(k in nm for k in ARMK):
                s=s+LAT*bump(z,1.24,0.10)-WA*bump(z,WC,0.10)-HI*bump(z,HC,0.15)
            w[:,0]=x*s
            if not any(k in nm for k in ARMK) and globals().get('DEPTH'):
                TD,CD,BF=DEPTH
                zc=[0.25,0.32,0.38,0.45,0.52,0.58,0.65,0.72,0.78,0.85,0.92]
                yc=[0.0205,0.022,0.0175,0.0075,-0.0065,-0.0075,-0.0065,-0.006,-0.006,0.016,-0.001]
                c=np.interp(z,zc,yc)
                sy=1+TD*bump(z,0.70,0.20)+CD*bump(z,0.36,0.09)
                legm=z<0.95
                w[legm,1]=c[legm]+(y[legm]-c[legm])*sy[legm]
                ytc=-0.025; fb=BF*bump(z,globals().get('BFC',1.07),globals().get('BFW',0.14)); fr=(y<ytc)&(z>0.9)&(z<1.25)
                w[fr,1]=ytc+(y[fr]-ytc)*(1-fb[fr])
                if globals().get('LBELLY'):
                    a_,c_,h_=LBELLY; wt=np.clip((ytc-w[:,1])/0.08,0,1)*bump(z,c_,h_); w[:,1]+=a_*wt
                if globals().get('GLUTE'):
                    a_,c_,h_=GLUTE; bk=(w[:,1]>ytc)&(np.abs(x)<0.17); f_=1+a_*bump(z,c_,h_); w[bk,1]=ytc+(w[bk,1]-ytc)*f_[bk]
        if globals().get('OBLG') and 'external oblique' in nm.lower():
            xc_,wd_,dp_,z0_,z1_=OBLG; ax_=np.abs(w[:,0]); g_=np.exp(-((ax_-xc_)/wd_)**2)
            zz_=np.clip((w[:,2]-z0_)/0.04,0,1)*np.clip((z1_-w[:,2])/0.04,0,1)
            d_=np.stack([w[:,0],w[:,1]-0.02],1); d_/=np.linalg.norm(d_,axis=1,keepdims=True)+1e-9
            w[:,0]-=d_[:,0]*dp_*g_*zz_; w[:,1]-=d_[:,1]*dp_*g_*zz_
        if globals().get('PEC') and 'pectoralis major' in nm.lower() and not (globals().get('PECNOAB') and 'abdominal part' in nm.lower()):
            k_,dz_,yr_=PEC[:3]; zr_=PEC[3] if len(PEC)>3 else 0.0
            zl_=w[:,2].min(); rz_=np.clip((w[:,2]-zl_)/zr_,0,1) if zr_>0 else np.ones(len(w)); rz_=rz_*rz_*(3-2*rz_)
            fr_=w[:,1]<yr_; ke_=1+(k_-1)*rz_; w[fr_,1]=yr_+(w[fr_,1]-yr_)*ke_[fr_]; w[:,2]+=dz_*np.clip((yr_-w[:,1])/0.05,0,1)
        if globals().get('TRAPUP') and 'trapezius' in nm.lower() and 'ascending' not in nm.lower():      # upper traps: a full slope from the neck to the shoulder instead of a flat shelf
            ax_=np.abs(w[:,0]); lf_=np.interp(ax_,[0.030,0.045,0.060,0.080,0.100,0.120,0.140,0.158,0.170],[0,0.006,0.020,0.031,0.033,0.026,0.014,0.004,0]); k_=np.clip((w[:,2]-1.365)/0.07,0,1); k_=k_*k_*(3-2*k_)
            w[:,2]+=TRAPUP*lf_*k_
        if globals().get('PECFLAT') and 'pectoralis major' in nm.lower():      # straight lower edge: whatever hangs below z0 is pulled up to a fraction of its drop
            z0_,kf_=PECFLAT; lw_=w[:,2]<z0_; w[lw_,2]=z0_-(z0_-w[lw_,2])*kf_
        if globals().get('ARMX') and isarm(nm,w):
            FA,HSC,FAC,FAW=ARMX
            el,wr=AJ[1 if w[:,0].mean()>0 else -1]; ab=wr-el; L2=ab@ab
            t=((w-el)@ab)/L2; base=el+np.clip(t,0,1)[:,None]*ab
            g=FA*bump(t,FAC,FAW); w=w+g[:,None]*(w-base)
            h=np.clip((t-0.90)/0.12,0,1); h=h*h*(3-2*h); w=w+(h*(HSC-1))[:,None]*(w-wr)
        if any(k in nm for k in globals().get('HIDEP',[])): ob.hide_render=True
        if globals().get('LAREC') and 'linea alba' in nm: w[:,1]+=LAREC
        if globals().get('PATELLA') and 'patella' in nm:
            pc=w.mean(0); w=pc+(w-pc)*PATELLA[0]; w[:,1]+=PATELLA[1]
        lo=w@Mi[:3,:3].T+Mi[:3,3]
        ob.data.vertices.foreach_set('co',lo.ravel()); ob.data.update()
    print('proportions applied')
if globals().get('DUMPPROF'):
    import numpy as np
    A=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        if 'deep' in str(ob.get('layer','')).lower(): continue
        M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); A.append(co.reshape(-1,3)@M[:3,:3].T+M[:3,3])
    np.save(DUMPPROF,np.vstack(A)); raise SystemExit

mus=toon('mus',globals().get('MUS',['#2a6a60','#4FA595','#7CCFC1','#B5EBE1']))
bone=toon('bone',globals().get('BONE',['#8a8270','#b8af98','#e2dac4','#f5efe0']))
ol=bpy.data.materials.new('outline'); ol.use_nodes=True; nt=ol.node_tree; nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(0.008,0.008,0.008,1)
tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); g=nt.nodes.new('ShaderNodeNewGeometry')
nt.links.new(g.outputs['Backfacing'],mx.inputs[0]); nt.links.new(em.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
n=0
for ob in list(bpy.data.objects):
    if ob.type!='MESH': continue
    lay=ob.get('layer','')
    if not lay:
        p=ob.parent
        while p and not lay: lay=p.name.lower(); p=p.parent
    isbone='skeleton' in str(lay).lower()
    if 'deep' in str(lay).lower():
        bpy.data.objects.remove(ob); continue
    nm_=str(ob.get('name',ob.name)).lower()
    if isbone and any(k in nm_ for k in ['frontal bone','parietal','occipital bone','temporal bone','sphenoid','zygomatic','nasal bone','sacrum','coccyx','coccyg']): isbone=False
    _mat=bone if isbone else mus
    if globals().get('GLOW') and not isbone and any(k in nm_ for k in GLOW[0]) and not any(k in nm_ for k in GLOW[1]):
        if 'glowmat' not in globals(): glowmat=toon('glow',GLOW[2])
        _mat=glowmat
    ob.data.materials.clear(); ob.data.materials.append(_mat); ob.data.materials.append(ol)
    if globals().get('INFLATE') and not isbone:
        if globals().get('GSUB') and 'gluteus' in str(ob.get('name',ob.name)).lower():
            ss_=ob.modifiers.new('gs','SUBSURF'); ss_.levels=GSUB; ss_.render_levels=GSUB
        dm=ob.modifiers.new('inf','DISPLACE'); dm.direction='NORMAL'; dm.mid_level=0.0
        _ws=ob.matrix_world.to_scale()[0]; _d=sorted([ob.dimensions[i] for i in range(3)])
        _mid=_d[1]
        _nm=str(ob.get('name',ob.name)).lower()
        if globals().get('OBLCUT') and 'external oblique' in _nm:
            import bmesh
            _M=np.array(ob.matrix_world); _c=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',_c); _W=_c.reshape(-1,3)@_M[:3,:3].T+_M[:3,3]
            _in=np.abs(_W[:,0])<OBLCUT
            if globals().get('OBLSPLIT'):
                _cp=ob.data.copy(); _b2=bmesh.new(); _b2.from_mesh(_cp); _b2.faces.ensure_lookup_table()
                _d2=[f for f in _b2.faces if not all(_in[v.index] for v in f.verts)]
                bmesh.ops.delete(_b2,geom=_d2,context='FACES'); _b2.to_mesh(_cp); _b2.free()
                _fo=bpy.data.objects.new('ObliqueFront'+('L' if _W[:,0].mean()>0 else 'R'),_cp); _fo.matrix_world=ob.matrix_world
                sc.collection.objects.link(_fo); _fo['name']='Oblique front '+('left' if _W[:,0].mean()>0 else 'right')
                _fd=_fo.modifiers.new('inf','DISPLACE'); _fd.direction='NORMAL'; _fd.mid_level=0.0; _fd.strength=INFLATE*globals().get('OBFF',0.15)/_fo.matrix_world.to_scale()[0]
                _fs=_fo.modifiers.new('sm','SMOOTH'); _fs.factor=0.6; _fs.iterations=6
                for p in _fo.data.polygons: p.use_smooth=True
            _bt=bmesh.new(); _bt.from_mesh(ob.data); _bt.faces.ensure_lookup_table()
            _dl=[f for f in _bt.faces if all(_in[v.index] for v in f.verts)]
            bmesh.ops.delete(_bt,geom=_dl,context='FACES'); _bt.to_mesh(ob.data); _bt.free(); ob.data.update()
        _small=any(k in _nm for k in ['hand','finger','digit','pollicis','thenar','lumbrical','interosse','palmar','palmaris brevis','foot','toe','hallucis','plantar','face','nasal','oris','oculi','labii','zygomaticus','buccinator','mentalis','risorius','procerus','corrugator','depressor','levator labii','nasalis','auricular'])
        _big=any(k in _nm for k in ['deltoid','pectoralis major','biceps brachii','triceps','brachialis','trapezius','latissimus','rectus femoris','vastus','gastrocnemius','soleus','gluteus maximus','gluteus medius','brachioradialis','infraspinatus','teres major','sternocleidomastoid'])
        _waist=any(k in _nm for k in ['oblique','transvers','linea alba','sheath','quadratus lumborum','pyramidalis'])
        _abs='rectus abdominis' in _nm
        _upper=any(k in _nm for k in ['deltoid','pectoralis','biceps brachii','triceps','brachialis','latissimus','brachioradialis','infraspinatus','teres','trapezius','flexor carpi','extensor carpi','flexor digitorum superficialis','serratus'])
        UB=globals().get('UPPER',1.7); AB=globals().get('ABS',0.15)
        _leg=any(k in _nm for k in ['vastus','rectus femoris','gastrocnemius','soleus','gluteus','sartorius','adductor','biceps femoris','semitend','semimembran','tensor fasciae','gracilis','iliotibial'])
        LG=globals().get('LEGF',1.7)
        _f=0.25 if _small else (UB if _upper else (AB if _abs else (LG if _leg else (1.7 if _big else (0.15 if _waist else 0.7)))))
        if 'external oblique' in _nm and globals().get('OBLF'): _f=OBLF
        if 'rectus sheath' in _nm and globals().get('SHEATHF'): _f=SHEATHF
        if 'pectoralis major' in _nm and globals().get('PECF'): _f=PECF
        if 'deltoid' in _nm and globals().get('DELTF') is not None: _f=DELTF      # flatter shoulder caps, no round balls
        if 'external oblique' in _nm and globals().get('OBLF'):
            _M=np.array(ob.matrix_world); _c=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',_c); _W=_c.reshape(-1,3)@_M[:3,:3].T+_M[:3,3]
            _x0,_x1=globals().get('OBLX',(0.085,0.125)); _s=np.clip((np.abs(_W[:,0])-_x0)/(_x1-_x0),0,1); _s=_s*_s*(3-2*_s)
            _lo=min(1.0,0.15/OBLF); _wt=_lo+(1-_lo)*_s
            vgo=ob.vertex_groups.new(name='oblw')
            for _i,_wv in enumerate(_wt.tolist()): vgo.add([_i],_wv,'REPLACE')
            dm.strength=INFLATE*_f/_ws; dm.vertex_group='oblw'

        if 'sternocleido' in _nm: _f=globals().get('SCMF',_f)
        if 'latissimus' in _nm and globals().get('LATF') is not None: _f=LATF      # no step on the back where the lat meets the trap
        if 'trapezius' in _nm and globals().get('TRAPF') is not None: _f=TRAPF      # upper traps step down with the flatter shoulders
        if 'ascending part' in _nm and 'trapezius' in _nm and globals().get('TRAPLOW'): _f=TRAPLOW      # lower traps must stay on top of the lats
        dm.strength=INFLATE*_f/_ws
        if globals().get('ARMX') and globals().get('HANDS3D'):
            _M=np.array(ob.matrix_world); _c=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',_c); _W=_c.reshape(-1,3)@_M[:3,:3].T+_M[:3,3]
            if len(_W) and isarm(_nm,_W):
                _el,_wr=AJ[1 if _W[:,0].mean()>0 else -1]; _ab=_wr-_el; _t=((_W-_el)@_ab)/(_ab@_ab)
                _a,_b=HANDS3D.get('inft',(0.72,0.92)); _h=np.clip((_t-_a)/(_b-_a),0,1); _h=_h*_h*(3-2*_h)
                _wt=1-_h
                if globals().get('FAFIX') and _f>0:
                    _r=min(1.0,FAFIX/(INFLATE*_f)); _s=np.clip((_t+0.05)/0.17,0,1); _s=_s*_s*(3-2*_s); _wt=_wt*(1+(_r-1)*_s)
                if _wt.min()<0.999:
                    vg=ob.vertex_groups.new(name='infw'); 
                    for _i,_wv in enumerate(_wt.tolist()): vg.add([_i],_wv,'REPLACE')
                    dm.vertex_group='infw'
        if globals().get('SMOOTHP') and any(k in _nm for k in SMOOTHP[0]):
            lsp=ob.modifiers.new('lsp','LAPLACIANSMOOTH'); lsp.iterations=SMOOTHP[1]; lsp.lambda_factor=SMOOTHP[2]; lsp.use_volume_preserve=True
        smm=ob.modifiers.new('sm','SMOOTH'); smm.factor=0.6; smm.iterations=6
        for p in ob.data.polygons: p.use_smooth=True
    if globals().get('SMOOTHFACE'):
        _P=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]; _cz=sum(p.z for p in _P)/8
        _kp=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','omohyoid','sternohyoid','sternothyroid','vertebra','atlas','axis']
        if _cz>1.47 and not any(k in nm_ for k in _kp):
            if any(k in nm_ for k in ['tooth','teeth','incisor','molar','canine','premolar','eyeball','eye ','lens','cornea','iris']):
                ob.hide_render=True
            else:
                fs_=ob.modifiers.new('fs','LAPLACIANSMOOTH'); fs_.iterations=SMOOTHFACE; fs_.lambda_factor=globals().get('FLAMB',0.6); fs_.use_volume_preserve=True
                for p in ob.data.polygons: p.use_smooth=True
    if USE_SHELL:
      sm=ob.modifiers.new('ol','SOLIDIFY')
      k=ob.matrix_world.to_scale()[0]; sm.thickness=(0.0035 if not isbone else 0.0025)/k; sm.offset=1; sm.use_flip_normals=True; sm.material_offset=1; sm.use_rim=False
    n+=1
print('meshes',n)


if globals().get('HEAD3D'):
    import bmesh, numpy as np
    H3=HEAD3D
    kp=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','vertebra','atlas','axis']
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); hobs=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        nm=str(ob.get('name',ob.name)).lower()
        _co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',_co); _co=_co.reshape(-1,3)
        _M=np.array(ob.matrix_world); czc=float((_co@_M[:3,:3].T+_M[:3,3])[:,2].mean()) if len(_co) else 0
        jaw=any(k in nm for k in ['masseter','mandible','temporalis','buccinator','pterygoid','maxilla','zygomatic','risorius','depressor','mentalis','orbicularis','levator labii','nasal','incisivus'])
        if any(k in nm for k in ['sternocleido','trapezius','splenius','semispinalis']) and H3.get('blendneck',True):
            ev=ob.evaluated_get(dg); me=ev.to_mesh(); mw=ob.matrix_world; wv=[mw@v.co for v in me.vertices]
            vmap={}
            for p in me.polygons:
                if all(wv[i].z>H3.get('blendz',1.51) for i in p.vertices):
                    for i in p.vertices:
                        if i not in vmap: vmap[i]=bm.verts.new(wv[i])
                    try: bm.faces.new([vmap[i] for i in p.vertices])
                    except Exception: pass
            ev.to_mesh_clear()
            if H3.get('trimneck'):
                bt=bmesh.new(); bt.from_mesh(ob.data); mw=ob.matrix_world
                dl=[f for f in bt.faces if all((mw@v.co).z>H3['trimneck'] for v in f.verts)]
                bmesh.ops.delete(bt,geom=dl,context='FACES'); bt.to_mesh(ob.data); bt.free(); ob.data.update()
        if not ((czc>1.46 or jaw) and not any(k in nm for k in kp)): continue
        if not H3.get('ears',True) and 'external ear' in nm: continue
        hobs.append(ob)
        if any(k in nm for k in ['tooth','teeth','incisor','molar','canine','premolar','eyeball','lens','cornea','iris','tongue']): continue
        ev=ob.evaluated_get(dg); me=ev.to_mesh(); mw=ob.matrix_world
        vs=[bm.verts.new(mw@v.co) for v in me.vertices]
        for p in me.polygons:
            try: bm.faces.new([vs[i] for i in p.vertices])
            except Exception: pass
        ev.to_mesh_clear()
    for ob in hobs: ob.hide_render=True
    if H3.get('neckin'):
        _nfy=globals().get('NFY',-0.008); NF=globals().get('NFR',(0.040,0.045,0.043)); z0n=H3['neckin']
        tb=bmesh.new(); bmesh.ops.create_cone(tb,cap_ends=True,segments=48,radius1=1.0,radius2=1.0,depth=1.0)
        for v in tb.verts:
            x,y,z=v.co; t=z+0.5; k=1.0+0.30*max(0,(0.35-t))/0.35
            yy=y*(NF[0] if y<0 else NF[1])*k
            v.co=(x*NF[2]*k, _nfy+yy, 1.34+t*0.26)
        dl=[f for f in tb.faces if all(v.co.z<z0n for v in f.verts)]; bmesh.ops.delete(tb,geom=dl,context='FACES')
        vm={}
        for v in tb.verts: vm[v]=bm.verts.new(v.co)
        for f in tb.faces:
            try: bm.faces.new([vm[v] for v in f.verts])
            except Exception: pass
        tb.free()
    hm_=bpy.data.meshes.new('headmerged'); bm.to_mesh(hm_); bm.free()
    ho=bpy.data.objects.new('HeadMerged',hm_); sc.collection.objects.link(ho)
    V=H3.get('vox',0.004)
    def add_remesh(): r=ho.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=V; r.use_smooth_shade=True
    def add_disp(st): d=ho.modifiers.new('d','DISPLACE'); d.direction='NORMAL'; d.mid_level=0.0; d.strength=st
    add_remesh()
    if H3.get('close',0): add_disp(H3['close']); add_remesh(); add_disp(-H3['close']); add_remesh()
    if H3.get('open',0): add_disp(-H3['open']); add_remesh(); add_disp(H3['open']); add_remesh()
    ls=ho.modifiers.new('ls','LAPLACIANSMOOTH'); ls.iterations=H3.get('smooth',4); ls.lambda_factor=0.6; ls.use_volume_preserve=True
    if H3.get('hmass'):
        _rp=globals().get('RAMPPOS')
        if _rp and H3.get('hshift'): globals()['RAMPPOS']=[max(0.0,p-H3['hshift']) if i>0 else p for i,p in enumerate(_rp)]
        hmat=toon('headmat',MUS); nt=hmat.node_tree; MS,za,zb=H3['hmass']
        if _rp: globals()['RAMPPOS']=_rp
        HC=H3.get('hcen',(0.0,0.0,1.62))
        gp=nt.nodes.new('ShaderNodeNewGeometry')
        sub=nt.nodes.new('ShaderNodeVectorMath'); sub.operation='SUBTRACT'; sub.inputs[1].default_value=HC; nt.links.new(gp.outputs['Position'],sub.inputs[0])
        nz=nt.nodes.new('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; nt.links.new(sub.outputs[0],nz.inputs[0])
        sxyz=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(gp.outputs['Position'],sxyz.inputs[0])
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=za; mr.inputs['From Max'].default_value=zb; mr.inputs['To Min'].default_value=0; mr.inputs['To Max'].default_value=MS; mr.clamp=True
        nt.links.new(sxyz.outputs['Z'],mr.inputs['Value'])
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.factor_mode='UNIFORM'
        nt.links.new(mr.outputs['Result'],mx.inputs['Factor']); nt.links.new(gp.outputs['Normal'],mx.inputs[4]); nt.links.new(nz.outputs[0],mx.inputs[5])
        nn=nt.nodes.new('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; nt.links.new(mx.outputs[1],nn.inputs[0])
        for nd in list(nt.nodes):
            if nd.type=='VECT_MATH' and nd.operation=='DOT_PRODUCT' and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node==gp.__class__ and False: pass
        for nd in list(nt.nodes):
            if nd.type=='VECT_MATH' and nd.operation=='DOT_PRODUCT' and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node.type=='NEW_GEOMETRY' and nd.inputs[0].links[0].from_node!=gp:
                nt.links.new(nn.outputs[0],nd.inputs[0])
        ho.data.materials.append(hmat)
    else:
        ho.data.materials.append(mus)
    ho.data.materials.append(ol)
    print('head3d merged',len(hobs))
    if H3.get('planar'):
        import numpy as np
        PH=H3['planar']
        dg2=bpy.context.evaluated_depsgraph_get(); ev=ho.evaluated_get(dg2); me_=ev.to_mesh()
        OLD=np.array([list(ho.matrix_world@v.co) for v in me_.vertices]); ev.to_mesh_clear()
        pts=[]
        cc=PH.get('cc',(0.0,0.004,1.645)); cr=PH.get('cr',(0.074,0.104,0.090))
        for i in range(24):
            for j in range(48):
                th=math.pi*i/23; ph=2*math.pi*j/48
                x=math.sin(th)*math.cos(ph); y=math.sin(th)*math.sin(ph); z=math.cos(th)
                if z<-0.35 and y<0.2: continue
                pts.append((cc[0]+x*cr[0],cc[1]+y*cr[1],cc[2]+z*cr[2]))
        BZ=PH.get('brow',1.625); BF=PH.get('browf',-0.122); BW=PH.get('broww',0.068)
        for sx in (-1,1):
            for zz in (BZ+0.012,BZ-0.006):
                pts+=[(sx*0.0,BF,zz),(sx*0.04,BF+0.004,zz),(sx*BW,BF+0.024,zz)]
            pts+=[(sx*PH.get('cheekw',0.066),PH.get('cheekf',-0.086),PH.get('cheekz',1.582))]
            pts+=[(sx*0.030,PH.get('facef',-0.114),1.575),(sx*0.026,PH.get('facef2',PH.get('facef',-0.114)+0.004),1.530)]
            pts+=[(sx*PH.get('jaww',0.058),PH.get('jawy',0.012),PH.get('jawz',1.512))]
            pts+=[(sx*PH.get('chinw',0.022),PH.get('chinf',-0.098),PH.get('chinz',1.492)),(sx*PH.get('chinw',0.022),PH.get('chinf',-0.098)+0.018,PH.get('chinz',1.492)-0.008)]
            pts+=[(sx*PH.get('ujw',0.042),-0.035,1.497)]
            if PH.get('midjaw'): pts+=[(sx*PH['midjaw'][0],PH['midjaw'][1],PH['midjaw'][2])]
        sel=OLD[(OLD[:,2]<1.535)&(OLD[:,1]>-0.02)]
        pts+=[tuple(p) for p in sel[::3]]
        bmp=bmesh.new()
        for p in pts: bmp.verts.new(p)
        bmesh.ops.convex_hull(bmp,input=bmp.verts[:])
        loose=[v for v in bmp.verts if not v.link_faces]; bmesh.ops.delete(bmp,geom=loose,context='VERTS')
        bmesh.ops.recalc_face_normals(bmp,faces=bmp.faces[:])
        pm=bpy.data.meshes.new('planarhead'); bmp.to_mesh(pm); bmp.free()
        for p in pm.polygons: p.use_smooth=True
        po=bpy.data.objects.new('PlanarHead',pm); sc.collection.objects.link(po)
        es=po.modifiers.new('es','EDGE_SPLIT'); es.split_angle=math.radians(PH.get('split',28)); es.use_edge_sharp=False
        po.data.materials.append(mus); po.data.materials.append(ol)
        if PH.get('blend'):
            nm_=bpy.data.meshes.new_from_object(ho.evaluated_get(dg2)); ho.modifiers.clear(); ho.data=nm_
            tmp=ho.copy(); tmp.data=nm_.copy(); sc.collection.objects.link(tmp)
            sw=tmp.modifiers.new('sw','SHRINKWRAP'); sw.target=po; sw.wrap_method='NEAREST_SURFACEPOINT'
            dg3=bpy.context.evaluated_depsgraph_get(); ev3=tmp.evaluated_get(dg3); m3=ev3.to_mesh()
            tgt=[v.co.copy() for v in m3.vertices]; ev3.to_mesh_clear()
            bf=PH['blend']
            bz0,bz1=PH.get('bz',(0.0,0.0))
            for v,t in zip(ho.data.vertices,tgt): v.co=v.co.lerp(t,bf*(min(1.0,max(0.0,(v.co.z-bz0)/(bz1-bz0))) if bz1>bz0 else 1.0))
            ho.data.update(); bpy.data.objects.remove(tmp)
            ls2=ho.modifiers.new('ls2','LAPLACIANSMOOTH'); ls2.iterations=PH.get('bsmooth',3); ls2.lambda_factor=0.5; ls2.use_volume_preserve=True
            po.hide_render=True
        else:
            ho.hide_render=True
        print('planar head built',len(pts))
    if globals().get('DUMPHEAD'):
        import numpy as np
        dg2=bpy.context.evaluated_depsgraph_get(); ev=ho.evaluated_get(dg2); me=ev.to_mesh()
        co=np.array([list(ho.matrix_world@v.co) for v in me.vertices]); np.save(DUMPHEAD,co); raise SystemExit
NFY=globals().get('NFY',-0.008)
if globals().get('HANDS3D'):
    import bmesh, numpy as np
    HH=HANDS3D; dg=bpy.context.evaluated_depsgraph_get(); nh=0
    def _wb(n):
        for o in bpy.data.objects:
            if o.type=='MESH' and str(o.get('name',o.name)).lower()==n.lower():
                M=np.array(o.matrix_world); c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    def _ax(P,ref):
        c=P.mean(0); u=np.linalg.svd(P-c)[2][0]; u=u if (c-ref)@u>0 else -u
        tt=(P-c)@u; return c+u*tt.min(), c+u*tt.max()
    _fib=np.array([[np.cos(2.39996*k)*np.sqrt(1-(1-2*(k+0.5)/64)**2),np.sin(2.39996*k)*np.sqrt(1-(1-2*(k+0.5)/64)**2),1-2*(k+0.5)/64] for k in range(64)])
    def _hull(bm,pts):
        tb=bmesh.new()
        for p in pts: tb.verts.new(tuple(float(x) for x in p))
        r=bmesh.ops.convex_hull(tb,input=tb.verts[:]); _dv=list({e for e in r['geom_interior']+r['geom_unused'] if isinstance(e,bmesh.types.BMVert)})
        if _dv: bmesh.ops.delete(tb,geom=_dv,context='VERTS')
        vm={v:bm.verts.new(v.co) for v in tb.verts}
        for f in tb.faces:
            try: bm.faces.new([vm[v] for v in f.verts])
            except Exception: pass
        tb.free()
    def _sph(c,r): return list(np.array(c)+r*_fib)
    def _cap(bm,a,b,ra,rb,seg=20): _hull(bm,_sph(a,ra)+_sph(b,rb))
    FN={'index':'second','middle':'third','ring':'fourth','little':'fifth'}
    for sg in (1,-1):
        S='left' if sg>0 else 'right'; el,wr=AJ[sg]; ab=wr-el; L2=float(ab@ab); cut=HH.get('cut',1.0)
        K=HH.get('k',1.0)*globals().get('ARMX',(0,1.0))[1]
        for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
            nm=str(ob.get('name',ob.name)).lower()
            M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); V=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
            if len(V)==0 or not isarm(nm,V) or (V[:,0].mean()>0)!=(sg>0): continue
            t=((V-el)@ab)/L2
            if t.max()<cut: continue
            if t.min()>cut-0.02 or np.median(t)>HH.get('hidemed',0.78): ob.hide_render=True; continue
            bt=bmesh.new(); bt.from_mesh(ob.data); bt.faces.ensure_lookup_table()
            dl=[f for f in bt.faces if any(t[v.index]>cut for v in f.verts)]
            bmesh.ops.delete(bt,geom=dl,context='FACES'); bt.to_mesh(ob.data); bt.free(); ob.data.update()
        bm=bmesh.new()
        mcs={}; FP={}
        FIST=('L' if sg>0 else 'R') in str(globals().get('POSE',{}).get('_fist','')) if globals().get('POSE') else False
        _m2=_wb(S.capitalize()+' second metacarpal bone'); _m5=_wb(S.capitalize()+' fifth metacarpal bone')
        axh0=ab/np.sqrt(L2); wd0=_m5.mean(0)-_m2.mean(0); wd0-=axh0*(wd0@axh0); wd0/=np.linalg.norm(wd0)
        PN=np.array([0,-1.0,0]); PN-=axh0*(PN@axh0)+wd0*(PN@wd0); PN/=np.linalg.norm(PN)
        BARG=FIST and globals().get('POSE',{}).get('_bar')
        if BARG:
            _hd=np.mean([_ax(_wb(S.capitalize()+' '+mn+' metacarpal bone'),wr)[1] for mn in FN.values()],0)
            _rb=globals().get('POSE',{}).get('_barr',0.0125); _rp0=HH.get('rpalm',0.0125)*K
            C0=_hd+PN*(_rp0*(0.85+HH.get('pad',0.8)*1.6)*HH.get('gpk',0.95)+_rb)-axh0*HH.get('gback',0.006)
            def _dl(p): q=p-C0; return np.linalg.norm(q-(q@wd0)*wd0)
        for f,mn in FN.items():
            mc=_wb(S.capitalize()+' '+mn+' metacarpal bone'); a,b=_ax(mc,wr); mcs[f]=(a,b)
            pts=[b]
            for ph in ('proximal','middle','distal'):
                P=_wb(ph.capitalize()+' phalanx of '+S+' '+f+' finger'); a2,b2=_ax(P,pts[-1]); pts.append(b2)
            if BARG:
                Rf=[HH.get('rp',0.0092)*K,HH.get('rm',0.0084)*K,HH.get('rd',0.0076)*K*0.9]
                for jn in range(3):
                    piv=np.array(pts[jn]); dv=np.array(pts[jn+1])-piv; dv/=np.linalg.norm(dv)
                    axr=np.cross(dv,PN); axr/=np.linalg.norm(axr); best=None
                    tgt=_rb+Rf[jn]*HH.get('gtk',1.0)
                    for ang in range(0,150,1):
                        Rm=np.array(mathutils.Matrix.Rotation(math.radians(ang),3,mathutils.Vector(axr)))
                        q=piv+Rm@(np.array(pts[jn+1])-piv)
                        # sample along segment to avoid penetration
                        ok=all(_dl(piv+(q-piv)*u)>=tgt*0.97 for u in (0.35,0.7,1.0))
                        if ok: best=ang
                        else: break
                    ang=best if best is not None else 0
                    Rm=np.array(mathutils.Matrix.Rotation(math.radians(ang),3,mathutils.Vector(axr)))
                    for q_ in range(jn+1,4): pts[q_]=piv+Rm@(np.array(pts[q_])-piv)
            elif FIST:
                for jn,ang in enumerate(HH.get('curl',(88,100,65))):
                    piv=np.array(pts[jn]); dv=np.array(pts[jn+1])-piv; dv/=np.linalg.norm(dv)
                    axr=np.cross(dv,PN); axr/=np.linalg.norm(axr); Rm=np.array(mathutils.Matrix.Rotation(math.radians(ang),3,mathutils.Vector(axr)))
                    for q in range(jn+1,4): pts[q]=piv+Rm@(np.array(pts[q])-piv)
            FP[f]=[np.array(p) for p in pts]
            rr={'index':1.0,'middle':1.04,'ring':0.97,'little':0.86}[f]*K
            R=[HH.get('rk',0.0105)*rr,HH.get('rp',0.0092)*rr,HH.get('rm',0.0084)*rr,HH.get('rd',0.0076)*rr]
            for i in range(3):
                pa=np.array(pts[i]); pb=np.array(pts[i+1])
                if i==2: pb=pb-(pb-pa)/np.linalg.norm(pb-pa)*R[3]*0.6
                _cap(bm,pa,pb,R[i],R[i+1])
            _cap(bm,a,b,HH.get('rpalm',0.0125)*K,R[0])
        heads=[mcs[f][1] for f in FN]; bases=[mcs[f][0] for f in FN]; rpl=HH.get('rpalm',0.0125)*K
        axh=ab/np.sqrt(L2); wd=np.array(bases[3])-np.array(bases[0]); wd-=axh*(wd@axh); wd/=np.linalg.norm(wd); nd=np.cross(axh,wd)
        t0=HH.get('wt0',0.86); c0=el+ab*t0
        Q=[]
        for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
            nm=str(ob.get('name',ob.name)).lower(); ev=ob.evaluated_get(dg); me=ev.to_mesh(); M=np.array(ob.matrix_world)
            co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); V=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; ev.to_mesh_clear()
            if len(V)==0 or not isarm(nm,V) or (V[:,0].mean()>0)!=(sg>0): continue
            tt=((V-el)@ab)/L2; Q.append(V[np.abs(tt-t0)<0.02])
        Q=np.vstack(Q)-c0; qw=Q@wd; qn=Q@nd
        cw=(qw.max()+qw.min())/2; cn=(qn.max()+qn.min())/2; ew=(qw.max()-qw.min())/2*HH.get('wfit',0.97); en=(qn.max()-qn.min())/2*HH.get('wfit',0.97)
        print('wrist section',round(ew,4),round(en,4))
        ring=[c0+wd*(cw+ew*np.cos(u))+nd*(cn+en*np.sin(u)) for u in np.linspace(0,2*np.pi,40,endpoint=False)]
        bc=np.mean(bases,0); bw=np.linalg.norm(np.array(bases[3])-np.array(bases[0]))/2*HH.get('bwk',0.8)
        bcw=(bc-c0)@wd; bcn=(bc-c0)@nd; bct=bc-wd*((bc-c0)@wd)-nd*((bc-c0)@nd)
        ring2=[bct+wd*(bcw+bw*np.cos(u))+nd*(bcn+en*HH.get('bnk',0.75)*np.sin(u)) for u in np.linspace(0,2*np.pi,40,endpoint=False)]
        ct=el+ab*(t0-HH.get('tdt',0.10)); tk=HH.get('tk',0.55)
        ring0=[ct+wd*(cw+ew*tk*np.cos(u))+nd*(cn+en*tk*np.sin(u)) for u in np.linspace(0,2*np.pi,40,endpoint=False)]
        _hull(bm,ring0+ring+ring2)
        palm=[]
        HA=[np.array(mcs[f][1]) for f in FN]; BA=[np.array(mcs[f][0]) for f in FN]
        for u in np.linspace(0.05,0.95,7):
            row=[BA[i]*(1-u)+HA[i]*u for i in range(4)]
            for v in np.linspace(0,1,7):
                x=v*3; i0=min(int(x),2); fr=x-i0; p=row[i0]*(1-fr)+row[i0+1]*fr
                bump_=np.sin(np.pi*v)*np.sin(np.pi*min(1,u*1.15))
                palm+=_sph(p-PN*rpl*HH.get('dome',0.35)*bump_,rpl*0.85)
                palm+=_sph(p+PN*rpl*HH.get('pad',0.8)*(1.6 if FIST else 1.0)*(0.4+0.6*bump_),rpl*0.85)
        for f in FN:
            pa,pb=mcs[f]
            for u in np.linspace(0,1,6): palm+=_sph(np.array(pa)*(1-u)+np.array(pb)*u,rpl)
            for u in np.linspace(0.1,0.8,4): palm+=_sph(np.array(pa)*(1-u)+np.array(pb)*u+PN*rpl*HH.get('pad',0.8)*(1.6 if FIST else 1.0),rpl*0.9)
        _hull(bm,palm)
        # thumb
        m1=_wb(S.capitalize()+' first metacarpal bone'); a,b=_ax(m1,wr)
        P1=_wb('Proximal phalanx of '+S+' thumb'); _,p1=_ax(P1,b); P2=_wb('Distal phalanx of '+S+' thumb'); _,p2=_ax(P2,p1)
        tr=HH.get('rt',0.011)*K; rth=HH.get('rthen',0.016)*K
        pc=(np.array(bases[0])*0.6+np.array(heads[0])*0.4)
        _hull(bm,_sph(a,rth)+_sph(b,tr*1.1)+_sph(pc,rpl)+_sph((np.array(a)+pc)/2,rth))
        if FIST:
            L1=np.linalg.norm(p1-b); L2_=np.linalg.norm(p2-p1)
            T=(FP['index'][1]+FP['index'][2]+FP['middle'][1]+FP['middle'][2])/4+PN*HH.get('rp',0.0092)*K*1.5
            d1=T-b; d1/=np.linalg.norm(d1); p1=b+d1*min(L1,np.linalg.norm(T-b)*0.6)
            d2=(T-p1); d2/=np.linalg.norm(d2); d2=d2*0.5+wd0*0.5; d2/=np.linalg.norm(d2); p2=p1+d2*L2_*1.0
            print('thumb',np.round(b,3),np.round(p1,3),np.round(p2,3),np.round(T,3))
        _cap(bm,b,p1,tr*1.08,tr*0.98)
        p2=p2-(p2-p1)/np.linalg.norm(p2-p1)*tr*0.5; _cap(bm,p1,p2,tr*0.98,tr*0.88)
        if FIST and globals().get('POSE',{}).get('_bar'):
            globals().setdefault('GRIPS',{})[sg]=C0.copy()
        if FIST and ('L' if sg>0 else 'R') in str(globals().get('POSE',{}).get('_db','')):
            DB=globals().get('DUMBBELL',{})
            ctr=np.mean([np.mean(FP[f],0) for f in FN],0)+PN*DB.get('pn',0.0)+axh0*DB.get('ax',0.0)
            half=np.linalg.norm(FP['little'][0]-FP['index'][0])/2+DB.get('gap',0.022)
            q=mathutils.Vector(wd0).to_track_quat('Z','Y').to_matrix().to_4x4()
            dbm=bmesh.new()
            def _cyl(off,r,L,seg=48):
                m_=mathutils.Matrix.Translation(mathutils.Vector(ctr+wd0*off))@q
                bmesh.ops.create_cone(dbm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=L,matrix=m_)
            hr=DB.get('hr',0.0135); pr=DB.get('pr',0.058); pt=DB.get('pt',0.028)
            if DB.get('hex'):
                hb=bmesh.new()
                m_=mathutils.Matrix.Translation(mathutils.Vector(ctr))@q
                bmesh.ops.create_cone(hb,cap_ends=True,segments=48,radius1=hr,radius2=hr,depth=2*half+0.02,matrix=m_)
                hme=bpy.data.meshes.new('dbh'); hb.to_mesh(hme); hb.free()
                for p_ in hme.polygons: p_.use_smooth=True
                hob_=bpy.data.objects.new('Dumbbell'+('L' if sg>0 else 'R')+'Handle',hme); sc.collection.objects.link(hob_)
                _r=globals().get('RIM'); globals()['RIM']=None
                hob_.data.materials.append(toon('chrome',DB.get('hcols',['#1d1f23','#3b3f46','#5c626b','#8a919b','#b9c0c8','#e2e7ec','#ffffff']),'LINEAR')); globals()['RIM']=_r
                hob_.data.materials.append(ol)
                HX=DB.get('hx',0.052); HT=DB.get('ht',0.062)
                for sgn in (-1,1):
                    _cyl(sgn*(half+0.004+HT/2),HX,HT,seg=6)
                    _cyl(sgn*(half+0.002),hr*1.45,0.006,seg=32)
            else:
                _cyl(0,hr,2*half+2*pt+0.03)
                for sgn in (-1,1):
                    _cyl(sgn*(half+0.006),hr*1.6,0.012)
                    _cyl(sgn*(half+0.012+pt/2),pr,pt); _cyl(sgn*(half+0.012+pt+pt*0.4),pr*0.82,pt*0.8)
            dme=bpy.data.meshes.new('db'); dbm.to_mesh(dme); dbm.free()
            for p_ in dme.polygons: p_.use_smooth=False
            dob=bpy.data.objects.new('Dumbbell'+('L' if sg>0 else 'R'),dme); sc.collection.objects.link(dob)
            bv=dob.modifiers.new('bv','BEVEL'); bv.width=DB.get('bev',0.002); bv.segments=3; bv.limit_method='ANGLE'
            _r=globals().get('RIM'); globals()['RIM']=None
            dob.data.materials.append(toon('iron',DB.get('cols',['#0e0e10','#1c1d21','#1c1d21','#2f3138','#2f3138','#4a4d56','#6b6f7a']),DB.get('interp','CONSTANT'))); globals()['RIM']=_r
            dob.data.materials.append(ol)
        hm=bpy.data.meshes.new('handm'); bm.to_mesh(hm); bm.free()
        hob=bpy.data.objects.new('HandMerged'+('L' if sg>0 else 'R'),hm); sc.collection.objects.link(hob)
        V_=HH.get('vox',0.0022)
        def _rm(): r=hob.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=V_; r.use_smooth_shade=True
        def _dp(st): d=hob.modifiers.new('d','DISPLACE'); d.direction='NORMAL'; d.mid_level=0.0; d.strength=st
        _rm()
        if HH.get('close'): _dp(HH['close']); _rm(); _dp(-HH['close']); _rm()
        ls=hob.modifiers.new('ls','LAPLACIANSMOOTH'); ls.iterations=HH.get('smooth',3); ls.lambda_factor=0.5; ls.use_volume_preserve=True
        _dg2=bpy.context.evaluated_depsgraph_get(); _me=bpy.data.meshes.new_from_object(hob.evaluated_get(_dg2))
        _bm=bmesh.new(); _bm.from_mesh(_me); _bm.verts.ensure_lookup_table(); _seen=set(); _isl=[]
        for v0 in _bm.verts:
            if v0.index in _seen: continue
            st=[v0]; comp=[]; _seen.add(v0.index)
            while st:
                v=st.pop(); comp.append(v)
                for e in v.link_edges:
                    o_=e.other_vert(v)
                    if o_.index not in _seen: _seen.add(o_.index); st.append(o_)
            _isl.append(comp)
        _big=max(len(c) for c in _isl); _dl=[v for c in _isl if len(c)<0.05*_big for v in c]
        if _dl: bmesh.ops.delete(_bm,geom=_dl,context='VERTS')
        _bm.to_mesh(_me); _bm.free(); hob.modifiers.clear(); hob.data=_me
        for p in hob.data.polygons: p.use_smooth=True
        print('hand islands',len(_isl),'removed',len(_isl)-1 if _dl else 0)
        hob.data.materials.append(mus); hob.data.materials.append(ol); nh+=1
        if FIST and globals().get('HANDSPLIT'):                                   # give every finger of a fist its own part, so the drawing can separate them
            _S='L' if sg>0 else 'R'; _sg=[]
            for _k,f in enumerate(FN):
                for _i in range(3): _sg.append((np.array(FP[f][_i]),np.array(FP[f][_i+1]),HH.get('rp',0.0092)*K,_k+1))
                _m0=np.array(mcs[f][0]); _m1=np.array(mcs[f][1]); _mk=_m0+(_m1-_m0)*0.66; _sg.append((_m0,_mk,rpl,0)); _sg.append((_mk,_m1,rpl,_k+1))      # knuckles belong to their finger
            _sg.append((np.array(b),np.array(p1),tr,5)); _sg.append((np.array(p1),np.array(p2),tr,5)); _sg.append((np.array(a),np.array(b),rth,0))
            _c=np.array([p_.center[:] for p_ in hob.data.polygons]); _D=[]
            for _a,_b,_r,_l in _sg:
                _d=_b-_a; _t=np.clip(((_c-_a)@_d)/(_d@_d),0,1); _D.append(np.linalg.norm(_c-_a-_t[:,None]*_d,axis=1)-_r)
            _lab=np.array([x[3] for x in _sg])[np.argmin(np.array(_D),0)]
            for _l in range(1,6):
                if (_lab==_l).sum()<20: continue
                _b2=bmesh.new(); _b2.from_mesh(hob.data); _b2.faces.ensure_lookup_table(); bmesh.ops.delete(_b2,geom=[_b2.faces[_i] for _i in np.where(_lab!=_l)[0]],context='FACES')
                _m2=hob.data.copy(); _b2.to_mesh(_m2); _b2.free(); _o2=bpy.data.objects.new('HandMergedF%d%s'%(_l,_S),_m2); sc.collection.objects.link(_o2)
            _b2=bmesh.new(); _b2.from_mesh(hob.data); _b2.faces.ensure_lookup_table(); bmesh.ops.delete(_b2,geom=[_b2.faces[_i] for _i in np.where(_lab!=0)[0]],context='FACES'); _b2.to_mesh(hob.data); _b2.free()
            print('fist split',_S,np.bincount(_lab))
    print('hands merged',nh)
if globals().get('NECKFILL'):
    import bmesh
    for ob in bpy.data.objects:
        nm=str(ob.get('name',ob.name)).lower()
        if ob.type=='MESH' and any(k in nm for k in ['sternohyoid','omohyoid','sternothyroid','thyrohyoid','hyoid','thyroid','cricoid','laryn','trachea','cricothyroid','digastric','mylohyoid','stylohyoid','geniohyoid','epiglott','arytenoid']): ob.hide_render=True
    nm2=bpy.data.meshes.new('neck'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=1.0,radius2=1.0,depth=1.0)
    for v in bm.verts:
        x,y,z=v.co; t=z+0.5; k=1.0+0.30*max(0,(0.35-t))/0.35
        NF=globals().get('NFR',(0.040,0.045,0.043))
        yy=y*(NF[0] if y<0 else NF[1])*k
        _ks=globals().get('NFSHRINK',1.0)
        v.co=(x*NF[2]*k*_ks, NFY+yy*_ks, 1.34+t*0.26)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(nm2); bm.free()
    for p in nm2.polygons: p.use_smooth=True
    nob=bpy.data.objects.new('NeckFill',nm2); sc.collection.objects.link(nob); nob.data.materials.append(mus); nob.data.materials.append(ol)
if globals().get('HAIR'):
    import bmesh, random
    random.seed(HAIR.get('seed',7))
    kp=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','omohyoid','sternohyoid','sternothyroid','vertebra','atlas','axis','external ear']
    lo=[1e9]*3; hi=[-1e9]*3
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        nm=str(ob.get('name',ob.name)).lower()
        P=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]
        if sum(p.z for p in P)/8>1.55 and not any(k in nm for k in kp) and not ob.hide_render:
            for p in P:
                for i in range(3): lo[i]=min(lo[i],p[i]); hi[i]=max(hi[i],p[i])
    C=mathutils.Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2+0.004,hi[2]-(hi[0]-lo[0])*0.62))
    R=mathutils.Vector(((hi[0]-lo[0])/2*1.04,(hi[1]-lo[1])/2*1.0,(hi[2]-C.z)*1.04))
    print('hair head',lo,hi,C,R)
    for ob in bpy.data.objects:
        nm=str(ob.get('name',ob.name)).lower()
        if ob.type=='MESH' and ('parietal bone' in nm or 'occipital bone' in nm): ob.hide_render=True
    _rim=globals().get('RIM'); globals()['RIM']=None
    hm=toon('hair',HAIR['cols'])
    globals()['RIM']=_rim
    if HAIR.get('mass'):
        nt=hm.node_tree; MS=HAIR['mass']
        gp=nt.nodes.new('ShaderNodeNewGeometry')
        sub=nt.nodes.new('ShaderNodeVectorMath'); sub.operation='SUBTRACT'; sub.inputs[1].default_value=tuple(C)
        nt.links.new(gp.outputs['Position'],sub.inputs[0])
        nrmz=nt.nodes.new('ShaderNodeVectorMath'); nrmz.operation='NORMALIZE'; nt.links.new(sub.outputs[0],nrmz.inputs[0])
        sc1=nt.nodes.new('ShaderNodeVectorMath'); sc1.operation='SCALE'; sc1.inputs['Scale'].default_value=MS
        sc2=nt.nodes.new('ShaderNodeVectorMath'); sc2.operation='SCALE'; sc2.inputs['Scale'].default_value=1-MS
        nt.links.new(nrmz.outputs[0],sc1.inputs[0]); nt.links.new(gp.outputs['Normal'],sc2.inputs[0])
        ad=nt.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; nt.links.new(sc1.outputs[0],ad.inputs[0]); nt.links.new(sc2.outputs[0],ad.inputs[1])
        nn=nt.nodes.new('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; nt.links.new(ad.outputs[0],nn.inputs[0])
        for nd in list(nt.nodes):
            if nd.type=='VECT_MATH' and nd.operation=='DOT_PRODUCT' and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node.type=='NEW_GEOMETRY':
                nt.links.new(nn.outputs[0],nd.inputs[0])
        HAIR['_massnode']=nn
    if HAIR.get('shine'):
        nt=hm.node_tree; em=[x for x in nt.nodes if x.type=='EMISSION'][0]; src=em.inputs['Color'].links[0].from_socket
        g=nt.nodes.new('ShaderNodeNewGeometry')
        dl=nt.nodes.new('ShaderNodeVectorMath'); dl.operation='DOT_PRODUCT'; dl.inputs[1].default_value=mathutils.Vector(rotL((-0.45,-0.55,0.70))).normalized()
        du=nt.nodes.new('ShaderNodeVectorMath'); du.operation='DOT_PRODUCT'; du.inputs[1].default_value=(0,0,1)
        _src=HAIR['_massnode'].outputs[0] if HAIR.get('_massnode') else g.outputs['Normal']
        nt.links.new(_src,dl.inputs[0]); nt.links.new(_src,du.inputs[0])
        m1=nt.nodes.new('ShaderNodeMath'); m1.operation='GREATER_THAN'; m1.inputs[1].default_value=HAIR['shine'][0]
        m2=nt.nodes.new('ShaderNodeMath'); m2.operation='GREATER_THAN'; m2.inputs[1].default_value=HAIR['shine'][1]
        m3=nt.nodes.new('ShaderNodeMath'); m3.operation='LESS_THAN'; m3.inputs[1].default_value=HAIR['shine'][2]
        nt.links.new(dl.outputs['Value'],m1.inputs[0]); nt.links.new(du.outputs['Value'],m2.inputs[0]); nt.links.new(du.outputs['Value'],m3.inputs[0])
        a1=nt.nodes.new('ShaderNodeMath'); a1.operation='MULTIPLY'; a2=nt.nodes.new('ShaderNodeMath'); a2.operation='MULTIPLY'
        nt.links.new(m1.outputs[0],a1.inputs[0]); nt.links.new(m2.outputs[0],a1.inputs[1]); nt.links.new(a1.outputs[0],a2.inputs[0]); nt.links.new(m3.outputs[0],a2.inputs[1])
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
        nt.links.new(a2.outputs[0],mx.inputs['Factor']); nt.links.new(src,mx.inputs['A']); mx.inputs['B'].default_value=lin(hexc(HAIR['shine'][3]))
        nt.links.new(mx.outputs['Result'],em.inputs['Color'])
    def hl(d): return HAIR.get('h0',-0.02)-0.28*d.y
    me=bpy.data.meshes.new('cap'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=40,radius=1.0)
    dele=[v for v in bm.verts if v.co.z<hl(v.co.normalized())]
    bmesh.ops.delete(bm,geom=dele,context='VERTS')
    CS=HAIR.get('cap',1.07)
    CZ=HAIR.get('capz',1.0)
    for v in bm.verts: v.co=mathutils.Vector((C.x+v.co.x*R.x*CS,C.y+v.co.y*R.y*CS,C.z+v.co.z*R.z*CS*(1+(CZ-1)*max(0,v.co.z)**1.5)))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    cap=bpy.data.objects.new('HairCap',me); sc.collection.objects.link(cap); me.materials.append(hm); me.materials.append(ol)
    def spike(name,p,dirv,L,r0,grav,nrm,flat=0.42,bend=0.0,curl=None,wave=0.0,wph=0.0,tipc=None,soft=False,wf=1.6,tr=0.0,tp=0.0):
        curl=curl if curl is not None else mathutils.Vector((0,0,0)); tipc=tipc if tipc is not None else mathutils.Vector((0,0,0))
        TCM=HAIR.get('tcmax',9.0)
        if tipc.length>TCM: tipc=tipc.normalized()*TCM
        _sd=nrm.cross(dirv.normalized()); _sd=_sd.normalized() if _sd.length>1e-6 else mathutils.Vector((1,0,0))
        dirv=dirv.normalized(); g=mathutils.Vector((0,0,-1))
        segs=14 if soft else 8; ring=10; vs=[]; fs=[]
        if name in globals().get('DBGH',()): print('DBGH',name,'d',tuple(round(x,3) for x in nrm),'dir',tuple(round(x,3) for x in dirv),'L',round(L,3),'grav',round(grav,2),'bend',round(bend,2),'wave',round(wave,3),'wf',round(wf,2),'tipc',tuple(round(x,2) for x in tipc),'curl',tuple(round(x,2) for x in curl))
        pts=[p+dirv*L*t+g*grav*L*t*t+nrm*bend*L*t*t+curl*L*t*t+_sd*wave*L*math.sin(math.pi*wf*t+wph)*t+tipc*L*t**3 for t in [i/segs for i in range(segs+1)]]
        for i,c in enumerate(pts):
            tan=(pts[min(i+1,segs)]-pts[max(i-1,0)]).normalized()
            bb=(nrm-tan*nrm.dot(tan)).normalized(); aa=tan.cross(bb).normalized()
            t=i/segs; r=r0*(tr+(1-tr)*((1-t**tp) if tp>0 else (1-t)**(1.0 if soft else 1.25)))*((0.80+0.20*min(1.0,t/0.2)) if soft else (0.35+0.65*min(1.0,t/0.28)**0.6))
            if i==segs:
                if tr>0: c=pts[segs-1]+(pts[segs]-pts[segs-1]).normalized()*r0*tr*0.9
                vs.append(tuple(c)); continue
            for k in range(ring):
                an=2*math.pi*k/ring; q=c+aa*math.cos(an)*r+bb*math.sin(an)*r*flat; vs.append(tuple(q))
        for i in range(segs-1):
            for k in range(ring): fs.append((i*ring+k,i*ring+(k+1)%ring,(i+1)*ring+(k+1)%ring,(i+1)*ring+k))
        tip=len(vs)-1; last=(segs-1)*ring
        for k in range(ring): fs.append((last+k,last+(k+1)%ring,tip))
        fs.append(tuple(range(ring))[::-1])
        m=bpy.data.meshes.new(name); m.from_pydata(vs,[],fs); m.update()
        for pp in m.polygons: pp.use_smooth=True
        o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); m.materials.append(hm); m.materials.append(ol)
    def onsurf(d,k=1.0):
        kz=k*(1+(CZ-1)*max(0,d.z)**1.5) if d.z>0 else k
        return mathutils.Vector((C.x+d.x*R.x*k,C.y+d.y*R.y*k,C.z+d.z*R.z*kz))
    n=0
    # bangs across the front hairline
    NB=HAIR.get('bangs',7)
    for i in range(NB):
        u=(i/(NB-1))*2-1
        d=mathutils.Vector((u*0.62,-0.70,0.42)).normalized()
        p=onsurf(d,0.95); nrm=d.copy()
        dv=mathutils.Vector((u*0.35+random.uniform(-0.08,0.08),-0.30,-1.0))
        spike('Hair%03d'%n,p,dv,random.uniform(0.085,0.115)*HAIR.get('bl',1.0),random.uniform(0.040,0.050),0.05,nrm,bend=0.15); n+=1
    # ---- flow-based clumps covering the whole scalp
    Wv=mathutils.Vector(HAIR.get('whorl',(0.0,0.45,0.89))).normalized()
    wn=Wv.copy(); wa=(wn.cross(mathutils.Vector((1,0,0)))).normalized(); wb=wn.cross(wa).normalized()
    for k in range(HAIR.get('whorlcover',6)):
        an=2*math.pi*k/6+0.3; tg=(wa*math.cos(an)+wb*math.sin(an))
        spike('Hair%03d'%n,onsurf(Wv,0.94),tg*0.95+wn*0.12,random.uniform(0.10,0.13),random.uniform(0.05,0.062),0.15,wn,bend=-0.1); n+=1
    W=mathutils.Vector(HAIR.get('whorl',(0.0,0.45,0.89))).normalized()
    NC=HAIR.get('n',80); gold=math.pi*(3-math.sqrt(5)); made=0
    for i in range(NC*3):
        if made>=NC: break
        zz=1-2*(i+0.5)/(NC*3); rr=math.sqrt(max(0,1-zz*zz)); th=gold*i
        d=mathutils.Vector((rr*math.cos(th),rr*math.sin(th),zz))
        if d.z<hl(d)+0.03: continue
        if d.y<-0.45 and d.z<0.55: continue          # lower fringe = explicit bangs
        p=onsurf(d,0.96); nrm=d.copy()
        flow=(d-W*d.dot(W)); flow=flow-nrm*flow.dot(nrm)
        if flow.length<1e-3: flow=mathutils.Vector((0,1,0))-nrm*nrm.y
        flow.normalize(); side=nrm.cross(flow).normalized()
        az=math.radians(random.uniform(-40,40)); tang=(flow*math.cos(az)+side*math.sin(az)).normalized()
        lift=math.radians(random.uniform(4,26) if d.z<0.85 else random.uniform(3,16))
        dv=tang*math.cos(lift)+nrm*math.sin(lift)
        u=random.random()
        if u<0.25: r0=random.uniform(0.058,0.072); L=random.uniform(0.12,0.16)
        elif u<0.75: r0=random.uniform(0.040,0.052); L=random.uniform(0.09,0.13)
        else: r0=random.uniform(0.024,0.034); L=random.uniform(0.06,0.10)
        L*=HAIR.get('sl',1.0)*(0.75 if abs(d.z)<0.5 else 1.0)
        grav=random.uniform(0.25,0.60)*(0.4 if d.z>0.8 else 1.0)
        curl=side*random.uniform(-0.35,0.35)
        spike('Hair%03d'%n,p,dv,L,r0,grav,nrm,bend=random.uniform(-0.15,0.35),curl=curl); n+=1; made+=1
    if HAIR.get('style')=='mane':
        rnd=random.uniform; RS=HAIR.get('rs',1.0); LS=HAIR.get('ls',1.0)
        up=mathutils.Vector((0,0,1))
        def lock(d,L,w,droop,flick,twist=0.0,fl=0.24,wv=0.14):
            d=d.normalized(); p=onsurf(d,0.95); nrm=d.copy()
            out=mathutils.Vector((d.x,d.y,0)); out=out.normalized() if out.length>1e-3 else mathutils.Vector((0,1,0))
            side=nrm.cross(out).normalized()
            dv=(out*(1-droop)+mathutils.Vector((0,0,-1))*droop+side*twist).normalized()
            nonlocal_n[0]+=1
            L*=rnd(*HAIR.get('lvar',(1,1))); dv=(dv+side*rnd(-1,1)*HAIR.get('tw',0)+nrm*rnd(0,1)*HAIR.get('lift',0)).normalized()
            spike('Hair%03d'%nonlocal_n[0],p,dv,L*LS,w*RS,0.25,nrm,flat=fl,bend=0.1,wave=wv*random.choice([-1,1]),wph=rnd(0,2),wf=rnd(1.3,2.0),tipc=out*flick+up*flick*0.6+side*rnd(-0.2,0.2),soft=True,tp=HAIR.get('tp',0.0))
        nonlocal_n=[n]
        # crown cowlicks
        for k in range(HAIR.get('cow',5)):
            az=rnd(0,2*math.pi); d=mathutils.Vector((0.25*math.sin(az),0.25*math.cos(az)+0.15,0.95))
            p=onsurf(d.normalized(),0.95); nrm=d.normalized(); nonlocal_n[0]+=1
            spike('Hair%03d'%nonlocal_n[0],p,mathutils.Vector((rnd(-0.4,0.4),0.5,0.85)),rnd(0.05,0.075)*LS,rnd(0.028,0.038)*RS,0.6,nrm,flat=0.35,bend=-0.3,wave=0.12,wph=rnd(0,2),wf=1.5,tipc=mathutils.Vector((rnd(-0.2,0.2),0.25,-0.15)),soft=True)
        # top layer sweeping outward
        for k in range(HAIR.get('ntop',16)):
            az=2*math.pi*(k+rnd(-0.3,0.3))/HAIR.get('ntop',16); z=rnd(0.62,0.85); r=math.sqrt(1-z*z)
            d=mathutils.Vector((r*math.sin(az),r*math.cos(az),z))
            lock(d,rnd(0.13,0.17),rnd(0.055,0.07),rnd(0.45,0.65),rnd(0.10,0.22),rnd(-0.3,0.3))
        # mid layer: sides and back, long, outward-flicking tips
        for k in range(HAIR.get('nmid',22)):
            az=2*math.pi*(k+rnd(-0.3,0.3))/HAIR.get('nmid',22); z=rnd(0.22,0.45); r=math.sqrt(1-z*z)
            d=mathutils.Vector((r*math.sin(az),r*math.cos(az),z))
            if d.y<-0.55: continue
            back=d.y>0.3
            lock(d,rnd(0.16,0.22)*(1.15 if back else 1.0),rnd(0.05,0.065),rnd(0.72,0.88),rnd(0.18,0.32),rnd(-0.25,0.25))
        # under layer near nape/ears, shorter, flicking out
        for k in range(HAIR.get('nlow',14)):
            az=2*math.pi*(k+rnd(-0.3,0.3))/HAIR.get('nlow',14); z=rnd(-0.05,0.15); r=math.sqrt(1-z*z)
            d=mathutils.Vector((r*math.sin(az),r*math.cos(az),z))
            if d.y<-0.35: continue
            lock(d,rnd(0.10,0.15),rnd(0.04,0.055),rnd(0.75,0.9),rnd(0.22,0.38),rnd(-0.3,0.3))
        # messy bangs over the eyes
        NB=HAIR.get('nb',9)
        for i in range(NB):
            u=(i/(NB-1))*2-1
            d=mathutils.Vector((u*0.6,-0.68,0.48+0.12*(1-abs(u))))
            p=onsurf(d.normalized(),0.95); nrm=d.normalized()
            dv=mathutils.Vector((u*0.45+rnd(-0.2,0.2),-0.45,-1.0)).normalized()
            nonlocal_n[0]+=1
            spike('Hair%03d'%nonlocal_n[0],p,dv,rnd(0.11,0.16)*LS*HAIR.get('bl',1.0),rnd(0.035,0.05)*RS,0.2,nrm,flat=0.25,bend=0.2,wave=rnd(0.08,0.14)*random.choice([-1,1]),wph=rnd(0,2),wf=rnd(1.3,1.9),tipc=mathutils.Vector((u*rnd(0.1,0.3)+rnd(-0.15,0.15),-0.1,rnd(0,0.1))),soft=True)
        n=nonlocal_n[0]
    if HAIR.get('style')=='messy':
        rnd=random.uniform; RV=lambda: mathutils.Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()
        # long heavy bangs over the face
        NB=HAIR.get('mbangs',12)
        for i in range(NB):
            u=(i/(NB-1))*2-1
            d=mathutils.Vector((u*0.70,-0.66,0.42+0.18*(1-abs(u))+rnd(-0.06,0.06))).normalized()
            p=onsurf(d,0.97); nrm=d.copy()
            dv=mathutils.Vector((u*0.30+rnd(-0.12,0.12),-HAIR.get('bfwd',0.55),-1.0))
            L=rnd(0.13,0.17)*(1.0-0.25*abs(u))*HAIR.get('bl',1.0)
            LW=HAIR.get('lwv',1.0); PT=HAIR.get('part',0.0)
            if PT and abs(u-PT)<0.10: L*=0.75
            dv=dv+mathutils.Vector(((u-PT)*HAIR.get('bsweep',0.12)*(1 if PT else 0),0,0))
            L*=rnd(0.75,1.2)
            sg=1 if i%2 else -1
            if HAIR.get('blv'):
                _br=random.Random(1000+i); L*=_br.uniform(*HAIR['blv'])*(1.0-HAIR.get('bedge',0.0)*abs(u)**2)
                tipc_b=mathutils.Vector(((1 if u>PT else -1)*_br.uniform(*HAIR.get('bflip2',(0.1,0.2))),0.12,0))
            spike('Hair%03d'%n,p,dv,L,rnd(0.032,0.048)*HAIR.get('rs',1.0),0.35,nrm,flat=0.35,bend=0.25,wave=rnd(0.07,0.12)*LW*random.choice([-1,1]),wph=rnd(0,1),wf=rnd(1.4,1.9),tipc=(lambda _leg: tipc_b if HAIR.get('blv') else _leg)(mathutils.Vector((sg*rnd(*HAIR.get('bflip',(0.06,0.14))),0.12,rnd(*HAIR.get('bflipz',(0,0)))))),soft=True,tr=HAIR.get('trb',0.0),tp=HAIR.get('tpb',0.0)); n+=1
        # main soft clumps: lift on top, then fall
        W=mathutils.Vector(HAIR.get('whorl',(0.0,0.45,0.89))).normalized()
        NC=HAIR.get('mn',95); gold=math.pi*(3-math.sqrt(5)); made=0
        for i in range(NC*3):
            if made>=NC: break
            zz=1-2*(i+0.5)/(NC*3); rr=math.sqrt(max(0,1-zz*zz)); th=gold*i
            d=mathutils.Vector((rr*math.cos(th),rr*math.sin(th),zz))
            if d.z<hl(d)+0.03: continue
            if d.y<-0.5 and d.z<0.6: continue
            p=onsurf(d,0.96); nrm=d.copy()
            flow=(d-W*d.dot(W)); flow=flow-nrm*flow.dot(nrm)
            if flow.length<1e-3: flow=mathutils.Vector((0,1,0))-nrm*nrm.y
            flow.normalize(); side=nrm.cross(flow).normalized()
            az=math.radians(rnd(-HAIR.get('azj',55),HAIR.get('azj',55)))
            _cr=random.random()<HAIR.get('cross',0.0); _ca=random.choice([-1,1])*math.radians(rnd(70,110))
            if _cr and d.z>=0.6: az+=_ca
            tang=(flow*math.cos(az)+side*math.sin(az)).normalized()
            lift=math.radians(rnd(*HAIR.get('liftt',(18,34))) if d.z>0.6 else rnd(*HAIR.get('lifts',(2,12))))
            dv=tang*math.cos(lift)+nrm*math.sin(lift)
            u=random.random()
            if u<0.3: r0=rnd(0.050,0.062); L=rnd(0.08,0.11)
            elif u<0.8: r0=rnd(0.036,0.046); L=rnd(0.065,0.09)
            else: r0=rnd(0.022,0.030); L=rnd(0.05,0.07)
            grav=rnd(*HAIR.get('gravl',(0.7,1.1))) if d.z<0.6 else (rnd(*HAIR.get('gravm',HAIR.get('gravt',(0.45,0.8)))) if d.z<HAIR.get('mz',0.0) else rnd(*HAIR.get('gravt',(0.45,0.8))))
            lw_=HAIR.get('lwv',1.0) if d.z<0.6 else 1.0
            if d.z<0.6:
                L*=rnd(0.7,1.3)*(HAIR.get('sideburn',1.0) if (d.y<0.1 and d.z<HAIR.get('sbz',0.35)) else 1.0)*HAIR.get('lowl',1.0)
                tang2=(tang+side*rnd(-0.2,0.2)*(lw_-1)).normalized(); dv=tang2*math.cos(lift)+nrm*math.sin(lift)
            spike('Hair%03d'%n,p,dv,L*HAIR.get('sl',1.0)*(0.85 if d.y>0.4 and d.z<0.3 else 1.0)*(HAIR.get('frontl',1.0) if d.y<-0.2 else 1.0),r0*HAIR.get('rs',1.0)*(HAIR.get('lowr',1.0) if d.z<0.6 else 1.0),grav,nrm,flat=0.38,tr=(HAIR.get('trl',0.0) if d.z<0.6 else HAIR.get('trt',0.0)),tp=(HAIR.get('tpl',0.0) if d.z<0.6 else HAIR.get('tpt',0.0)),wf=(rnd(2.2,3.0) if lw_>1 else 1.6),bend=rnd(-0.25,0.05) if d.z<0.6 else rnd(*HAIR.get('bendt',(0.0,0.25))),curl=side*rnd(-0.3,0.3),wave=min(HAIR.get('wmax',9.0),rnd(0.10,0.22)*HAIR.get('wv',1.0)*lw_)*random.choice([-1,1]),wph=rnd(0,2),tipc=(mathutils.Vector((0,0,rnd(*HAIR.get('flipz',(0,0))))) if d.z<0.6 else mathutils.Vector((0,0,0)))+side*rnd(-0.45,0.45)*HAIR.get('tcs',1.0)*lw_+nrm*((random.choice(HAIR.get('tipn',[0.5,-0.4,-0.7]))*rnd(0.2,0.5)*lw_) if d.z<0.6 else rnd(*HAIR.get('toptip',(0,0.3)))),soft=True); n+=1; made+=1
        CSN=HAIR.get('crownspikes',0)
        for k in range(CSN):
            az=2*math.pi*(k+rnd(-0.25,0.25))/max(CSN,1)+0.3
            zz=rnd(*HAIR.get('csz',(0.72,0.9))); rr_=math.sqrt(1-zz*zz)
            d=mathutils.Vector((rr_*math.sin(az),rr_*math.cos(az)+0.12,zz)).normalized()
            if d.y<-0.6: continue
            p=onsurf(d,0.96); nrm=d.copy()
            out=mathutils.Vector((d.x,d.y,0)); out=out.normalized() if out.length>1e-3 else mathutils.Vector((0,1,0))
            el=math.radians(rnd(*HAIR.get('csel',(25,45))))
            dv=(out*math.cos(el)+mathutils.Vector((0,0,1))*math.sin(el)+mathutils.Vector((0,0.25,0))).normalized()
            spike('Hair%03d'%n,p,dv,rnd(*HAIR.get('csl',(0.10,0.14))),rnd(*HAIR.get('csr',(0.035,0.048))),rnd(0.25,0.45),nrm,flat=0.38,bend=rnd(0.0,0.15),wave=rnd(0.04,0.09)*random.choice([-1,1]),wph=rnd(0,2),wf=1.4,tipc=out*rnd(0.05,0.15),soft=True); n+=1
        for k in range(HAIR.get('tufts',0)):
            az=rnd(0,2*math.pi); rr_=rnd(0.0,0.35); d=mathutils.Vector((rr_*math.sin(az),rr_*math.cos(az)+0.2,1.0)).normalized()
            p=onsurf(d,0.97); nrm=d.copy(); bk=mathutils.Vector((math.sin(az)*0.5,0.6+math.cos(az)*0.3,0))
            spike('Hair%03d'%n,p,(nrm*rnd(0.35,0.6)+bk).normalized(),rnd(0.025,0.042),rnd(0.012,0.018),rnd(0.3,0.6),nrm,flat=0.45,bend=rnd(0.1,0.4),wave=rnd(0.1,0.2),wph=rnd(0,2),wf=1.6,tipc=bk*rnd(0.2,0.4),soft=True); n+=1
        # thin curling flyaways
        for i in range(HAIR.get('wisps',12)):
            for _ in range(50):
                d=RV()
                if d.z>hl(d)+0.10 and not (d.y<-0.55 and d.z<0.5): break
            p=onsurf(d,0.99); nrm=d.copy(); side=nrm.cross(mathutils.Vector((0,0,1))); side=side.normalized() if side.length>1e-3 else mathutils.Vector((1,0,0))
            dv=nrm*rnd(0.3,0.8)+side*rnd(-0.8,0.8)+mathutils.Vector((0,0.3,-0.2))
            spike('Hair%03d'%n,p,dv,rnd(0.05,0.09),rnd(0.006,0.010),rnd(0.2,0.6),nrm,flat=0.6,bend=rnd(-0.2,0.5),wave=rnd(0.15,0.3)*random.choice([-1,1]),wph=rnd(0,3),tipc=side*rnd(-0.6,0.6),soft=True); n+=1
    print('hair spikes',n)

if globals().get('FACEWRAP'):
    import bmesh
    kp=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','omohyoid','sternohyoid','sternothyroid','vertebra','atlas','axis']
    bm=bmesh.new(); hb=[1e9,-1e9,1e9,-1e9,1e9,-1e9]; hobs=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        P=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]; czc=sum(p.z for p in P)/8
        nm=str(ob.get('name',ob.name)).lower()
        jaw=any(k in nm for k in ['masseter','mandible','temporalis','buccinator','pterygoid','digastric','mylohyoid','geniohyoid','hyoid'])
        if any(k in nm for k in kp) and 'vertebra' not in nm and max(p.z for p in P)>1.50:
            mw=ob.matrix_world
            for v in ob.data.vertices:
                wv=mw@v.co
                if wv.z>1.50: bm.verts.new(wv)
            continue
        if (czc>1.47 or jaw) and not any(k in nm for k in kp) and 'external ear' not in nm:
            hobs.append(ob); mw=ob.matrix_world
            if globals().get('NONOSE') and any(k in nm for k in ['nasal','nasalis','nose','procerus','levator labii','oris','labii','mentalis','risorius','incisivus','depressor septi','nasi','tooth','teeth','incisor','molar','canine','premolar','concha','septum','vomer','lacrimal']): continue
            vs=[bm.verts.new(mw@v.co) for v in ob.data.vertices]
            for p in ob.data.polygons:
                try: bm.faces.new([vs[i] for i in p.vertices])
                except Exception: pass
            for p in P:
                hb[0]=min(hb[0],p.x);hb[1]=max(hb[1],p.x);hb[2]=min(hb[2],p.y);hb[3]=max(hb[3],p.y);hb[4]=min(hb[4],p.z);hb[5]=max(hb[5],p.z)
    tm=bpy.data.meshes.new('ht'); bm.to_mesh(tm); bm.free()
    tgt=bpy.data.objects.new('HeadTarget',tm); sc.collection.objects.link(tgt); tgt.hide_render=True
    for ob in hobs: ob.hide_render=True
    bm=bmesh.new(); bm.from_mesh(tm)
    _zs=[v.co.z for v in bm.verts]; _z0=min(_zs); _z1=max(_zs); _zm=_z0+(_z1-_z0)*0.55
    _cx=sum(v.co.x for v in bm.verts)/len(bm.verts)
    for v in bm.verts:
        if v.co.z<_zm:
            t=(_zm-v.co.z)/(_zm-_z0); v.co.x=_cx+(v.co.x-_cx)*(1+JAWW*math.sin(math.pi*min(t,1)*0.85))
    bmesh.ops.convex_hull(bm,input=bm.verts[:])
    for f in [f for f in bm.faces if False]: pass
    hm=bpy.data.meshes.new('hw'); bm.to_mesh(hm); bm.free()
    hw=bpy.data.objects.new('HeadWrap',hm); sc.collection.objects.link(hw)
    # drop interior verts left by hull op
    bm=bmesh.new(); bm.from_mesh(hm)
    loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS'); bm.to_mesh(hm); bm.free()
    rm_=hw.modifiers.new('rm','REMESH'); rm_.mode='VOXEL'; rm_.voxel_size=0.004
    ls_=hw.modifiers.new('ls','LAPLACIANSMOOTH'); ls_.iterations=FACEWRAP; ls_.lambda_factor=1.0; ls_.use_volume_preserve=True
    ls2=hw.modifiers.new('ls2','LAPLACIANSMOOTH'); ls2.iterations=6; ls2.lambda_factor=0.6; ls2.use_volume_preserve=True
    for p in hm.polygons: p.use_smooth=True
    hw.data.materials.append(mus); hw.data.materials.append(ol)
    print('headwrap done',len(hobs))

if globals().get('FACELESS'):
    import bmesh
    keep=['sternocleido','trapezius','splenius','levator scapulae','scalen','platysma','semispinalis','longus colli','omohyoid','sternohyoid','sternothyroid','vertebra','atlas','axis']
    hb=[1e9,-1e9,1e9,-1e9,1e9,-1e9]; rm=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH']:
        P=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]
        cz=sum(p.z for p in P)/8; nm=str(ob.get('name',ob.name)).lower()
        throat=any(k in nm for k in ['hyoid','larynx','laryn','thyroid','cricoid','digastric','mylohyoid','stylohyoid','geniohyoid','thyrohyoid','trachea','epiglott','arytenoid','constrictor'])
        if throat or any(k in nm for k in ['omohyoid','sternohyoid','sternothyroid']): rm.append(ob); continue
        if cz>HEAD_Z and not any(k in nm for k in keep):
            for p in P:
                hb[0]=min(hb[0],p.x);hb[1]=max(hb[1],p.x);hb[2]=min(hb[2],p.y);hb[3]=max(hb[3],p.y);hb[4]=min(hb[4],p.z);hb[5]=max(hb[5],p.z)
            rm.append(ob)
    for ob in rm: bpy.data.objects.remove(ob)
    print('removed head parts',len(rm),hb)
    cx=(hb[0]+hb[1])/2; cy=(hb[2]+hb[3])/2; cz=(hb[4]+hb[5])/2
    rx=0.079; ry=(hb[3]-hb[2])/2*0.93; rz=(hb[5]-hb[4])/2*0.97; cz=cz-0.004
    me=bpy.data.meshes.new('head'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=48,radius=1.0)
    for v in bm.verts:
        x,y,z=v.co
        t=max(0.0,-z)            # lower half taper toward jaw/chin
        x*=1-0.24*t**1.6; y*=1-0.06*t
        if z>0: x*=1+0.04*z*(1-z)
        if y<0: y*=1.0
        v.co=(cx+x*rx, cy+y*ry, cz+z*rz)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    hob=bpy.data.objects.new('Head',me); sc.collection.objects.link(hob)
    hob.data.materials.append(mus); hob.data.materials.append(ol)
    nm2=bpy.data.meshes.new('neck'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=1.0,radius2=1.0,depth=1.0)
    for v in bm.verts:
        x,y,z=v.co; k=1.0+0.18*(0.5-z)
        v.co=(cx+x*0.040*k, cy+0.006+y*0.045*k, 1.43+(z+0.5)*0.12)
    bm.to_mesh(nm2); bm.free()
    for p in nm2.polygons: p.use_smooth=True
    nob=bpy.data.objects.new('NeckFill',nm2); sc.collection.objects.link(nob); nob.data.materials.append(mus); nob.data.materials.append(ol)

if globals().get('SHORTS',False):
    # ---- shorts lofted from the evaluated (inflated) body
    import numpy as np
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d, gaussian_filter
    SP=SHORTS if isinstance(SHORTS,dict) else {}
    SH_TOP=SP.get('top',0.975); SH_BOT=SP.get('bot',0.67); ZC=SP.get('zc',0.83); OFF=SP.get('off',0.011); FL=SP.get('flare',0.012)
    dgs=bpy.context.evaluated_depsgraph_get(); pts=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        nm=str(ob.get('name',ob.name))
        if nm.startswith('Hair') or nm.startswith('HandMerged'): continue
        _cut=SP.get('fit') and any(k in nm.lower() for k in SP.get('trimp',['iliotibial','tensor fasciae']))      # cut away under the cloth, so only measured below the cut
        mw=ob.matrix_world; P=[mw@mathutils.Vector(c) for c in ob.bound_box]
        if max(p.z for p in P)<SH_BOT-0.02 or min(p.z for p in P)>SH_TOP+0.02: continue
        if abs(sum(p.x for p in P)/8)>0.195: continue
        if globals().get('ARMX') and 'ARMK' in globals() and any(k in nm.lower() for k in ARMK) and abs(sum(p.x for p in P)/8)>0.155: continue   # forearms hang beside the hips
        ev=ob.evaluated_get(dgs); me=ev.to_mesh(); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); ev.to_mesh_clear()
        co=co.reshape(-1,3); M=np.array(mw); co=co@M[:3,:3].T+M[:3,3]
        if globals().get('DBGS'):
            for z_ in (0.86,0.90,0.94,0.96,0.975,0.99,1.0):
                q_=co[(np.abs(co[:,2]-z_)<0.008)]
                if len(q_) and np.abs(q_[:,0]).max()>0.10: print('W',z_,round(float(np.abs(q_[:,0]).max()),3),nm)
        pts.append(co[(co[:,2]>SH_BOT-0.03)&(co[:,2]<(SH_BOT+SP.get('lift',0.045)+0.03 if _cut else SH_TOP+0.03))])
    pts=np.vstack(pts)
    N=96
    if globals().get('DBGS'): raise SystemExit
    def tube(sel,z0,z1,off=None,flare=0.0,fz=None,inner=0):
        off=OFF if off is None else off
        zs=np.arange(z0,z1+1e-6,0.005); P=pts[sel]
        cs=[];R=[]
        for z in zs:
            q=P[np.abs(P[:,2]-z)<0.02][:,:2]
            c=q.mean(0) if len(q) else np.zeros(2); cs.append(c)
        cs=np.array(cs); cs=np.stack([gaussian_filter1d(cs[:,0],4,mode='nearest'),gaussian_filter1d(cs[:,1],4,mode='nearest')],1)
        for z,c in zip(zs,cs):
            q=P[np.abs(P[:,2]-z)<0.02][:,:2]-c
            ang=(np.arctan2(q[:,1],q[:,0])%(2*math.pi)); rad=np.hypot(q[:,0],q[:,1])
            b=(ang/(2*math.pi)*N).astype(int)%N; r=np.zeros(N); np.maximum.at(r,b,rad)
            if (r==0).any():
                k=np.where(r>0)[0]; r=np.interp(np.arange(N),k,r[k],period=N)
            R.append(r)
        R=np.array(R)
        R=maximum_filter1d(R,3 if SP.get('fit') else 7,axis=1,mode='wrap'); R=maximum_filter1d(R,3 if SP.get('fit') else 5,axis=0,mode='nearest')
        R=gaussian_filter(R,(2,3),mode=('nearest','wrap'))+off
        if flare and fz is not None:
            R=R+flare*np.clip((fz-zs)/(fz-z0),0,1)[:,None]**1.5
        vs=[];fs=[]
        LIFT=SP.get('lift',0.045)
        for j,(z,c) in enumerate(zip(zs,cs)):
            for k in range(N):
                a=2*math.pi*(k+0.5)/N; zz=z
                if inner:
                    w_=max(0.0,-inner*math.cos(a))**1.5; t_=(z-z0)/max(1e-6,(zs[-1]-z0)); zz=z+LIFT*w_*(1-t_)
                vs.append((c[0]+math.cos(a)*R[j,k],c[1]+math.sin(a)*R[j,k],zz))
        for j in range(len(zs)-1):
            for k in range(N): fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
        return vs,fs
    _rim=globals().get('RIM'); globals()['RIM']=None
    shorts_mat=toon('shorts',SP.get('cols',['#0a0a0c','#141519','#1f2127','#30333c'])); globals()['RIM']=_rim
    def mk(name,vs,fs,sub=1):
        m=bpy.data.meshes.new(name); m.from_pydata(vs,[],fs); m.update()
        for p in m.polygons: p.use_smooth=True
        o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); o.data.materials.append(shorts_mat); o.data.materials.append(ol); o['layer']='shorts'
        if sub: s_=o.modifiers.new('ss','SUBSURF'); s_.levels=1; s_.render_levels=1
        return o
    allsel=np.ones(len(pts),bool)
    mk('ShortsHip',*tube(allsel,ZC+SP.get('hipb',0.0),SH_TOP))
    mk('ShortsLegR',*tube((pts[:,0]<0)&(pts[:,2]<ZC+SP.get('legtop',0.09)+0.03),SH_BOT,ZC+SP.get('legtop',0.09),flare=FL,fz=ZC-0.01,inner=-1))
    mk('ShortsLegL',*tube((pts[:,0]>0)&(pts[:,2]<ZC+SP.get('legtop',0.09)+0.03),SH_BOT,ZC+SP.get('legtop',0.09),flare=FL,fz=ZC-0.01,inner=1))
    _wb=mk('Waistband',*tube(allsel,SH_TOP-0.026,SH_TOP+0.004,off=OFF+SP.get('wbo',0.004)))
    globals()['RIM']=None; _wbm=toon('waistband',SP.get('wbcols',['#121317','#1c1d23','#1c1d23','#272931'])); globals()['RIM']=_rim
    _wb.data.materials[0]=_wbm
    import bmesh
    zlo=SH_BOT+SP.get('lift',0.045)+0.015; zhi=SH_TOP-0.02; ncut=0
    SKINSAMP=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        nm=str(ob.get('name',ob.name))
        if nm.startswith(('Hair','HandMerged','Shorts','Waistband','Head','Planar')): continue
        ev=ob.evaluated_get(dgs); me=ev.to_mesh(); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); ev.to_mesh_clear()
        V_=co.reshape(-1,3)@np.array(ob.matrix_world)[:3,:3].T+np.array(ob.matrix_world)[:3,3]
        if len(V_)==0: continue
        if 'isarm' in globals() and isarm(nm.lower(),V_): continue
        if abs(V_[:,0].mean())>0.155 and 0.68<V_[:,2].mean()<1.46: continue
        if ((V_[:,2]>0.5)&(V_[:,2]<1.15)).any(): SKINSAMP.append((nm,V_))
    TP=SP.get('trimp',['iliotibial','tensor fasciae'])
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        nm=str(ob.get('name',ob.name))
        if nm.startswith(('Hair','HandMerged','Shorts','Waistband')): continue
        if not SP.get('trim',False) and not any(k in nm.lower() for k in TP): continue
        M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); W=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        if len(W)==0 or ('isarm' in globals() and isarm(nm.lower(),W)): continue
        ins=(W[:,2]>zlo)&(W[:,2]<(9.0 if any(k in nm.lower() for k in TP) else zhi))&(np.abs(W[:,0])<SP.get('xlim',0.27))
        if not ins.any(): continue
        if ins.all(): ob.hide_render=True; ncut+=1; continue
        bt=bmesh.new(); bt.from_mesh(ob.data); bt.faces.ensure_lookup_table()
        _tp=any(k in nm.lower() for k in TP)
        dl=[f for f in bt.faces if (any if _tp else all)(ins[v.index] for v in f.verts)]
        if dl:
            bmesh.ops.delete(bt,geom=dl,context='FACES'); bt.to_mesh(ob.data); ob.data.update(); ncut+=1
        bt.free()
    print('shorts built; trimmed',ncut)
def _make_eyes():
    import numpy as np
    from mathutils.bvhtree import BVHTree
    E=globals()['EYES'] if isinstance(globals()['EYES'],dict) else {}
    ho=bpy.data.objects.get('HeadMerged'); dge=bpy.context.evaluated_depsgraph_get()
    bb=[ho.matrix_world@mathutils.Vector(c) for c in ho.bound_box]
    print('headbb z',round(min(p.z for p in bb),3),round(max(p.z for p in bb),3),'y',round(min(p.y for p in bb),3),round(max(p.y for p in bb),3))
    bvh=BVHTree.FromObject(ho.evaluated_get(dge),dge)
    M=ho.matrix_world; Mi=M.inverted()
    def hit(p,d):
        lo=Mi@mathutils.Vector(p); ld=(Mi.to_3x3()@mathutils.Vector(d)).normalized()
        r=bvh.ray_cast(lo,ld)
        if r[0] is None: return None,None
        return M@r[0],(M.to_3x3()@r[1]).normalized()
    emat=bpy.data.materials.new('eyewhite'); emat.use_nodes=True; nt=emat.node_tree; nt.nodes.clear()
    o_=nt.nodes.new('ShaderNodeOutputMaterial'); em_=nt.nodes.new('ShaderNodeEmission'); em_.inputs[0].default_value=E.get('col',(1,1,1,1)); em_.inputs[1].default_value=E.get('glow',1.0)
    nt.links.new(em_.outputs[0],o_.inputs[0])
    EZ=E.get('z',1.56); EX=E.get('x',0.031); W=E.get('w',0.024); Hh=E.get('h',0.0085); TL=math.radians(E.get('tilt',12)); OUT=E.get('out',0.0022)
    for sg in (1,-1):
        p,n=hit((sg*EX,-0.5,EZ),(0,1,0))
        if p is None: print('eye miss'); continue
        n=mathutils.Vector((n.x,n.y,0)).normalized()*0.6+n*0.4; n.normalize()
        t=mathutils.Vector((0,0,1)).cross(n).normalized()*(-1 if sg<0 else 1); b=n.cross(t).normalized()
        if b.z<0: b=-b
        vs=[]; NS=E.get('seg',24)
        top=[];bot=[]
        for k in range(NS+1):
            u=k/NS; x=(u-0.5)*W
            yt=Hh*math.sin(math.pi*u)**E.get('pt',0.7)*(1+E.get('skew',0.35)*(u-0.5)*2)+E.get('brow',0.0)*Hh*(u-0.5)*2
            yb=-Hh*E.get('lower',0.55)*math.sin(math.pi*u)**E.get('pb',1.1)
            top.append((x,yt)); bot.append((x,yb))
        ring=top+bot[::-1][1:-1]
        cx=sum(q[0] for q in ring)/len(ring); cy=sum(q[1] for q in ring)/len(ring)
        def place(x,y):
            xr=x*math.cos(TL)-y*math.sin(TL); yr=x*math.sin(TL)+y*math.cos(TL)
            q=p+t*xr+b*yr
            h2,_=hit(q+n*0.03,-n)
            return (h2 if h2 is not None else q)+n*OUT
        m=len(ring); RS=[0.25,0.5,0.75,1.0]
        V=[place(cx,cy)]
        for rr in RS: V+=[place(cx+(x-cx)*rr,cy+(y-cy)*rr) for x,y in ring]
        F=[(0,1+k,1+(k+1)%m) for k in range(m)]
        for li in range(len(RS)-1):
            o0=1+li*m; o1=1+(li+1)*m
            F+=[(o0+k,o1+k,o1+(k+1)%m,o0+(k+1)%m) for k in range(m)]
        me=bpy.data.meshes.new('eye'); me.from_pydata([tuple(v) for v in V],[],F); me.update()
        eo=bpy.data.objects.new('Eye'+('L' if sg>0 else 'R'),me); sc.collection.objects.link(eo); eo.data.materials.append(emat)
    print('eyes placed')
if globals().get('EYES'): _make_eyes()
if globals().get('FOREARM') and globals().get('ARMX'):
    import numpy as np
    FA_=FOREARM; _r=globals().get('RIM'); globals()['RIM']=None
    fmat=toon('fore',FA_['cols'],FA_.get('interp','LINEAR')); globals()['RIM']=_r
    nf=0
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        nm=str(ob.get('name',ob.name))
        if nm.startswith(('Hair','Shorts','Waistband','Eye','Dumbbell')): continue
        if nm.startswith('HandMerged'): continue
        M_=np.array(ob.matrix_world); c_=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',c_); W_=c_.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]
        if len(W_)==0: continue
        if not nm.startswith('HandMerged'):
            if not isarm(nm.lower(),W_): continue
            el_,wr_=AJ[1 if W_[:,0].mean()>0 else -1]; ab_=wr_-el_; t_=((W_-el_)@ab_)/(ab_@ab_)
            if np.median(t_)<FA_.get('tmin',0.12) and not any(k in nm.lower() for k in FA_.get('incl',['anconeus'])): continue
        if nm.startswith('HandMerged') and not FA_.get('hand',False):
            pass
        for si,sl in enumerate(ob.material_slots):
            if sl.material==mus: ob.material_slots[si].material=fmat; nf+=1
        ob['fore']=1
    # blended hand material: gray skin ramp mixed with red by a per-vertex weight
    hm_=fmat.copy(); hm_.name='handmix'; nt=hm_.node_tree
    cr=[n for n in nt.nodes if n.type=='VALTORGB'][0]
    cr2=nt.nodes.new('ShaderNodeValToRGB'); r2=cr2.color_ramp; r2.interpolation='CONSTANT'
    mr=[n for n in mus.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp
    r2.elements[0].position=mr.elements[0].position; r2.elements[0].color=mr.elements[0].color
    r2.elements[1].position=mr.elements[1].position; r2.elements[1].color=mr.elements[1].color
    for e in list(mr.elements)[2:]:
        e2=r2.elements.new(e.position); e2.color=e.color
    nt.links.new(cr.inputs[0].links[0].from_socket,cr2.inputs[0])
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='redw'; at.attribute_type='GEOMETRY'
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MIX'
    outs=[(l.to_socket) for l in list(cr.outputs[0].links)]
    for l in list(cr.outputs[0].links): nt.links.remove(l)
    nt.links.new(at.outputs['Fac'],mx.inputs['Factor']); nt.links.new(cr2.outputs[0],mx.inputs['A']); nt.links.new(cr.outputs[0],mx.inputs['B'])
    for so in outs: nt.links.new(mx.outputs['Result'],so)
    for sg_ in (1,-1):
        ho_=bpy.data.objects.get('HandMerged'+('L' if sg_>0 else 'R'))
        if ho_ is None: continue
        el_,wr_=AJ[sg_]; ab_=wr_-el_
        M_=np.array(ho_.matrix_world); c_=np.empty(len(ho_.data.vertices)*3); ho_.data.vertices.foreach_get('co',c_); W_=c_.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]
        t_=((W_-el_)@ab_)/(ab_@ab_); a0,a1=FA_.get('fade',(0.82,0.93))
        w_=np.clip((a1-t_)/(a1-a0),0,1); w_=w_*w_*(3-2*w_)
        at_=ho_.data.attributes.new('redw','FLOAT','POINT'); at_.data.foreach_set('value',w_.astype(np.float32))
        for si,sl in enumerate(ho_.material_slots):
            if sl.material==mus: ho_.material_slots[si].material=hm_
    if FA_.get('tcols'):
        tm=fmat.copy(); tm.name='foretend'; nt=tm.node_tree
        cr=[n for n in nt.nodes if n.type=='VALTORGB'][0]
        cr2=nt.nodes.new('ShaderNodeValToRGB'); r2=cr2.color_ramp; r2.interpolation=cr.color_ramp.interpolation
        TC=FA_['tcols']; RP=globals().get('RAMPPOS')
        r2.elements[0].position=RP[0]; r2.elements[0].color=lin(hexc(TC[0])); r2.elements[1].position=RP[1]; r2.elements[1].color=lin(hexc(TC[1]))
        for p_,c_ in zip(RP[2:],TC[2:]): e=r2.elements.new(p_); e.color=lin(hexc(c_))
        nt.links.new(cr.inputs[0].links[0].from_socket,cr2.inputs[0])
        at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='tend'; at.attribute_type='GEOMETRY'
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'
        outs=[l.to_socket for l in list(cr.outputs[0].links)]
        for l in list(cr.outputs[0].links): nt.links.remove(l)
        nt.links.new(at.outputs['Fac'],mx.inputs['Factor']); nt.links.new(cr.outputs[0],mx.inputs['A']); nt.links.new(cr2.outputs[0],mx.inputs['B'])
        for so in outs: nt.links.new(mx.outputs['Result'],so)
        ta,tb=FA_.get('tend',(0.66,0.84))
        for ob in [o for o in bpy.data.objects if o.type=='MESH' and o.get('fore')]:
            M_=np.array(ob.matrix_world); c_=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',c_); W_=c_.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]
            el_,wr_=AJ[1 if W_[:,0].mean()>0 else -1]; ab_=wr_-el_; t_=((W_-el_)@ab_)/(ab_@ab_)
            w_=np.clip((t_-ta)/(tb-ta),0,1); w_=w_*w_*(3-2*w_)
            e0=FA_.get('etend',0.0)
            if e0>0: w_=np.maximum(w_,np.clip((e0-t_)/e0,0,1)**2)
            at_=ob.data.attributes.new('tend','FLOAT','POINT'); at_.data.foreach_set('value',w_.astype(np.float32))
            for si,sl in enumerate(ob.material_slots):
                if sl.material==fmat: ob.material_slots[si].material=tm
    if FA_.get('anat'):
        _r=globals().get('RIM'); globals()['RIM']=None
        bmat=toon('ivory',FA_.get('bcols',['#6e6454','#9c907a','#9c907a','#d6ccb6','#d6ccb6','#efe8d8','#fffaf0']),'LINEAR'); globals()['RIM']=_r
        WB=['radius','ulna','scaphoid','lunate','triquetr','pisiform','trapezium','trapezoid','capitate','hamate']+FA_.get('wextra',[])
        win=[]
        for o in bpy.data.objects:
            if o.type!='MESH' or o.hide_render: continue
            nm=str(o.get('name',o.name)); nl=nm.lower()
            if nm.startswith('HandMerged'): o.hide_render=True; continue
            if any(k in nl for k in WB) and ('left' in nl or 'right' in nl) and not any(m in nl for m in ('carpi','ulnaris','radialis','digitorum','pollicis','indicis','digiti','retinaculum','pronator','supinator','brachioradialis','anconeus')):
                for si,sl in enumerate(o.material_slots):
                    if si==0: o.material_slots[si].material=bmat
                win.append(nm)
            elif o.get('fore') or 'retinaculum' in nl: win.append(nm)
        import bmesh
        WT=FA_.get('wt',1.03); BT=FA_.get('bt',0.72)
        drop_=[]
        for nm in win:
            o=[x for x in bpy.data.objects if str(x.get('name',x.name))==nm][0]
            M_=np.array(o.matrix_world); c_=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c_); W_=c_.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]
            el_,wr_=AJ[1 if W_[:,0].mean()>0 else -1]; ab_=wr_-el_; t_=((W_-el_)@ab_)/(ab_@ab_)
            isb=nm.lower().endswith(('radius','ulna'))
            if np.median(t_)>WT: drop_.append(nm); continue
            bad=(t_<BT) if isb else (t_>WT)
            if FA_.get('keept') and not isb and not any(k in nm.lower() for k in WB if k not in ('radius','ulna')):
                if not any(k in nm.lower() for k in FA_['keept']) and 'retinaculum' not in nm.lower(): bad=bad|(t_>FA_.get('cutt',0.9))
                if 'retinaculum' in nm.lower(): bad=bad|np.ones(len(t_),bool)
            isbone=any(k in nm.lower() for k in WB) and not any(m in nm.lower() for m in ('carpi','ulnaris','radialis','digitorum','pollicis','indicis','digiti','retinaculum','pronator','supinator','brachioradialis','anconeus'))
            if not isbone and FA_.get('thin'):
                t0_,k_=FA_['thin']; u_=ab_/np.linalg.norm(ab_)
                h_=np.clip((t_-t0_)/0.08,0,1); h_=h_*h_*(3-2*h_)
                V_=W_.copy(); bins=np.round(t_/0.02)
                for b_ in np.unique(bins[h_>0]):
                    m_=bins==b_; c0=V_[m_].mean(0); d_=V_[m_]-c0; d_-=np.outer(d_@u_,u_)
                    V_[m_]-=d_*(1-k_)*h_[m_][:,None]
                Mi=np.linalg.inv(M_); L_=V_@Mi[:3,:3].T+Mi[:3,3]
                o.data.vertices.foreach_set('co',L_.ravel()); o.data.update()
            if not bad.any(): continue
            bt_=bmesh.new(); bt_.from_mesh(o.data); bt_.faces.ensure_lookup_table()
            bmesh.ops.delete(bt_,geom=[f for f in bt_.faces if any(bad[v.index] for v in f.verts)],context='FACES'); bt_.to_mesh(o.data); bt_.free(); o.data.update()
        win=[w_ for w_ in win if w_ not in drop_]
        import json as _js; _js.dump(win,open(OUT.replace('.png','_win.json'),'w'))
        print('anat window parts',len(win))
    print('forearm parts',nf)
if globals().get('POSE'):
    import numpy as np
    from mathutils import Matrix, Vector
    dgp=bpy.context.evaluated_depsgraph_get()
    def bpts(name):
        for ob in bpy.data.objects:
            if ob.type=='MESH' and ob.get('name',ob.name)==name:
                M=np.array(ob.matrix_world); co=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',co); return co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    def zmax(n): P=bpts(n); return P[P[:,2].argmax()]
    def zmin(n):
        P=bpts(n)
        if P is None or len(P)==0: raise RuntimeError('empty bone '+n)
        return P[P[:,2].argmin()]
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
        J.update({s+'mc':mc,s+'sh':sh,s+'el':el,s+'wr':wr,s+'ht':ht,s+'hp':hp,s+'kn':kn,s+'an':an,s+'to':to,s+'cs':cs})
    J['pel']=bpts('Fifth lumbar vertebra').mean(0); J['pelb']=np.array([0,J['pel'][1],J['Lhp'][2]-0.02])
    J['chest']=(bpts('First thoracic vertebra').mean(0)*0.45+J['pel']*0.55)
    J['nb']=bpts('First thoracic vertebra').mean(0); J['hd']=bpts('Atlas').mean(0); J['top']=J['hd']+np.array([0,0,0.2])
    # bones: name:(parent,head,tail)
    B={'root':(None,'pelb','pel'),'spine':('root','pel','chest'),'chest':('spine','chest','nb'),'neck':('chest','nb','hd'),'head':('neck','hd','top')}
    for s in 'LR':
        B.update({s+'clav':('chest',s+'cs',s+'sh'),s+'up':(s+'clav',s+'sh',s+'el'),s+'lo':(s+'up',s+'el',s+'wr'),s+'hand':(s+'lo',s+'wr',s+'mc'),s+'fing':(s+'hand',s+'mc',s+'ht'),
                  s+'th':('root',s+'hp',s+'kn'),s+'sn':(s+'th',s+'kn',s+'an'),s+'ft':(s+'sn',s+'an',s+'to')})
    if globals().get('DUMPJ'):
        import pickle; pickle.dump((J,B),open(DUMPJ,'wb')); raise SystemExit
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
    bi={b:i for i,b in enumerate(names)}
    def segd(V,i):
        a=segA[i]; ab=segB[i]-a; t=np.clip(((V-a)@ab)/(ab@ab),0,1); return np.linalg.norm(V-(a+t[:,None]*ab),axis=1)
    CEN=['root','spine','chest','neck','head']
    def weights(V,force=None,cls=None,sd=0):
        Wt=np.zeros((len(V),len(names)))
        if force is not None: Wt[:,bi[force]]=1; return Wt
        if cls is None:
            c=V.mean(0); sd=1 if c[0]>0 else -1
            if abs(c[0])>POSE.get('_armx',0.155) and 0.68<c[2]<1.46: cls='arm'
            elif c[2]<POSE.get('_legz',0.84): cls='leg'
            else: cls='torso'
        S='L' if sd>0 else 'R'
        if cls=='arm': cand=[S+'clav',S+'up',S+'lo',S+'hand',S+'fing']
        elif cls=='leg': cand=[S+'th',S+'sn',S+'ft','root']
        else: cand=CEN+['Lclav','Lup','Rclav','Rup','Lth','Rth']
        D=np.full((len(V),len(names)),9.0)
        for b in cand:
            i=bi[b]; d=segd(V,i)
            if cls=='torso' and b[1:] in ('clav','up'):
                d=d+np.maximum(0,np.linalg.norm(V-J[b[0]+'sh'],axis=1)-POSE.get('_shr',0.07))*4
                if b[0]=='L': d[V[:,0]<0.02]=9
                else: d[V[:,0]>-0.02]=9
            if cls=='torso' and b[1:]=='th':
                d=d+np.maximum(0,np.linalg.norm(V-J[b[0]+'hp'],axis=1)-POSE.get('_hpr',0.08))*4*np.where(V[:,2]<J[b[0]+'hp'][2]-POSE.get('_glz',0.03),POSE.get('_glk',0.0),1.0)
                if b[0]=='L': d[V[:,0]<0.0]=9
                else: d[V[:,0]>0.0]=9
            if cls=='leg' and b=='root':
                d=d+np.maximum(0,np.linalg.norm(V-J[S+'hp'],axis=1)-0.06)*4
            D[:,i]=d
        dm=D.min(1,keepdims=True); Wt=np.exp(-((D-dm)/tau)**2); Wt[D>=8.9]=0; Wt/=Wt.sum(1,keepdims=True)+1e-12; return Wt
    for o in bpy.data.objects:
        if o.type=='MESH' and any(k in str(o.get('name',o.name)).lower() for k in POSE.get('_hide',['teres minor'])): o.hide_render=True
    _all=[(o,o.matrix_world.copy()) for o in bpy.data.objects]
    for o,m in _all: o.parent=None
    for o,m in _all: o.matrix_world=m
    bpy.context.view_layer.update(); dgp=bpy.context.evaluated_depsgraph_get()
    n_=0; JOBS=[]; BV=[]; BW=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]:
        ev=ob.evaluated_get(dgp); me=bpy.data.meshes.new_from_object(ev)
        mw=np.array(ob.matrix_world); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); V=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        if len(V)==0: continue
        nm=str(ob.get('name',ob.name))
        cloth=nm.startswith('Shorts') or nm=='Waistband'
        if nm.startswith('Eye'): Wt=weights(V,'head')
        elif nm.startswith('Dumbbell'): Wt=weights(V,nm[8]+'hand')
        elif nm.startswith('HandMerged'):
            S_=nm[-1]; Wt=weights(V); e_,w_=J[S_+'el'],J[S_+'wr']; ab_=w_-e_
            tt=((V-e_)@ab_)/(ab_@ab_); h=np.clip((tt-POSE.get('_wt0',0.92))/POSE.get('_wtw',0.14),0,1); h=h*h*(3-2*h)
            Lo=np.zeros_like(Wt); Lo[:,bi[S_+'lo']]=1
            Wt=Lo*(1-h[:,None])+Wt*h[:,None]
        elif cloth: Wt=None
        else:
            Wt=weights(V,'head' if nm.startswith('Hair') else None, 'torso' if nm in ('HeadMerged','PlanarHead','NeckFill') else None)
            if not nm.startswith(('Hair','HandMerged','Head','Planar')) and not ('isarm' in globals() and isarm(nm.lower(),V)) and not (abs(V[:,0].mean())>POSE.get('_armx',0.155) and 0.68<V[:,2].mean()<1.46):
                sel=(V[:,2]>0.5)&(V[:,2]<1.15)&(np.abs(V[:,0])<0.3)
                if sel.any(): BV.append(V[sel]); BW.append(Wt[sel])
        JOBS.append((ob,me,V,Wt,nm))
    if globals().get('SKINSAMP'):
        BV=[];BW=[]
        for nm_s,V_ in SKINSAMP:
            W_=weights(V_); sel=(V_[:,2]>0.5)&(V_[:,2]<1.15)&(np.abs(V_[:,0])<0.3)
            if sel.any(): BV.append(V_[sel]); BW.append(W_[sel])
    if BV:
        from scipy.spatial import cKDTree
        BV=np.vstack(BV); BW=np.vstack(BW); KT=cKDTree(BV)
    def _twist(V,Wt=None,S_=None):
        V=V.copy()
        for S in 'LR':
            ang=POSE.get('_tw'+S,0)
            if not ang: continue
            e_,w_=J[S+'el'],J[S+'wr']; ab_=w_-e_; L_=np.linalg.norm(ab_); u_=ab_/L_
            t_=((V-e_)@ab_)/(L_*L_)
            side=(V[:,0]>0) if S=='L' else (V[:,0]<0)
            if Wt is not None: m_=Wt[:,bi[S+'lo']]+Wt[:,bi[S+'hand']]+Wt[:,bi[S+'fing']]
            else: m_=np.ones(len(V))
            s_=np.clip(t_,0,1); s_=s_*s_*(3-2*s_); th=np.radians(ang)*s_*m_*side
            rl=POSE.get('_roll'+S,0)
            if rl:
                if Wt is not None: hw_=Wt[:,bi[S+'hand']]+Wt[:,bi[S+'fing']]
                else: hw_=np.clip((t_-0.93)/0.1,0,1)
                th=th+np.radians(rl)*hw_*side
            p_=V-e_; par=(p_@u_)[:,None]*u_; perp=p_-par; cr=np.cross(u_,perp)
            V=e_+par+perp*np.cos(th)[:,None]+cr*np.sin(th)[:,None]
        return V
    for ob,me,V,Wt,nm in JOBS:
        if Wt is None:
            d,ix=KT.query(V,k=POSE.get('_ck',10)); w=1.0/(d+1e-4)**2; w/=w.sum(1,keepdims=True)
            Wt=(BW[ix]*w[...,None]).sum(1)
        V=_twist(V,Wt)
        Vh=np.c_[V,np.ones(len(V))]
        out=np.zeros_like(V)
        for i in np.where(Wt.max(0)>1e-4)[0]:
            out+=Wt[:,i:i+1]*(Vh@TM[i].T)[:,:3]
        me.vertices.foreach_set('co',out.ravel()); me.update()
        ob.modifiers.clear(); ob.data=me; ob.matrix_world=Matrix.Identity(4); n_+=1
    print('posed objects',n_)
    if POSE.get('_bar') and globals().get('GRIPS'):
        import bmesh
        def Pp(b,p): return (TM[bi[b]]@np.r_[p,1.0])[:3]
        gL=Pp('Lhand',_twist(GRIPS[1][None])[0]); gR=Pp('Rhand',_twist(GRIPS[-1][None])[0])
        elL=Pp('Llo',J['Lel']); elR=Pp('Rlo',J['Rel']); wrL=Pp('Llo',J['Lwr']); wrR=Pp('Rlo',J['Rwr'])
        _r=globals().get('RIM'); globals()['RIM']=None
        chrome=toon('barchrome',['#1d1f23','#3b3f46','#5c626b','#8a919b','#b9c0c8','#e2e7ec','#ffffff'],'LINEAR')
        pad=toon('benchpad',['#060607','#0c0c0e','#121316','#18191c','#1f2024','#2a2c31','#3a3d44'],'LINEAR')
        steel=toon('benchsteel',['#2b2d31','#44474d','#5d6168','#7b8088','#9aa0a8','#bfc4cb','#e4e7ea'],'LINEAR')
        globals()['RIM']=_r
        def addobj(name,bm,mat,smooth=True):
            me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth=smooth
            o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.data.materials.append(mat); o.data.materials.append(ol); return o
        def cyl(bm,a,b,r,seg=40):
            a=np.array(a,float); b=np.array(b,float); d=b-a; L=float(np.linalg.norm(d))
            q=mathutils.Vector(d/L).to_track_quat('Z','Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=L,matrix=mathutils.Matrix.Translation(mathutils.Vector((a+b)/2))@q)
        ax=(gR-gL)/np.linalg.norm(gR-gL); BA=POSE.get('_barlen',0.30)
        bm=bmesh.new(); cyl(bm,gL-ax*BA,gR+ax*BA,0.0125)
        for e,sg_ in ((gL-ax*BA,-1),(gR+ax*BA,1)):
            cyl(bm,e,e+sg_*ax*0.012,0.022); cyl(bm,e+sg_*ax*0.012,e+sg_*ax*0.15,0.019)
        addobj('Barbell',bm,chrome)
        # plates
        bm=bmesh.new()
        for e,sg_ in ((gL-ax*BA,-1),(gR+ax*BA,1)):
            cyl(bm,e+sg_*ax*0.02,e+sg_*ax*0.05,POSE.get('_plr',0.085),seg=48)
        po=addobj('BarPlates',bm,pad,False); bv=po.modifiers.new('bv','BEVEL'); bv.width=0.004; bv.segments=3
        # bench pad under forearms
        fz=min(elL[2],elR[2],wrL[2],wrR[2])-POSE.get('_fr',0.028)
        y0=max(elL[1],elR[1])+0.07; y1=max(wrL[1],wrR[1])+0.035
        x0=min(elL[0],elR[0],gL[0],gR[0])-0.22; x1=max(elL[0],elR[0],gL[0],gR[0])+0.22
        PT=0.055
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0,matrix=mathutils.Matrix.Translation(((x0+x1)/2,(y0+y1)/2,fz-PT/2))@mathutils.Matrix.Diagonal((x1-x0,y0-y1,PT,1)))
        pobj=addobj('BenchPad',bm,pad,False); bv=pobj.modifiers.new('bv','BEVEL'); bv.width=0.015; bv.segments=4
        # frame + legs to the floor
        allz=[]
        for o in bpy.data.objects:
            if o.type=='MESH' and not o.hide_render and o.name not in ('BenchPad','Barbell','BarPlates'):
                c_=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c_)
                if len(c_): allz.append(c_.reshape(-1,3)[:,2].min())
        floor=min(allz)
        bm=bmesh.new()
        def box(c,sz): bmesh.ops.create_cube(bm,size=1.0,matrix=mathutils.Matrix.Translation(c)@mathutils.Matrix.Diagonal((sz[0],sz[1],sz[2],1)))
        box(((x0+x1)/2,(y0+y1)/2,fz-PT-0.02),(x1-x0-0.04,y0-y1-0.06,0.04))
        for xx in (x0+0.06,x1-0.06):
            box((xx,(y0+y1)/2,(fz-PT-0.04+floor)/2),(0.05,0.05,fz-PT-0.04-floor))
            box((xx,(y0+y1)/2,floor+0.02),(0.06,(y0-y1)+0.25,0.04))
        sobj=addobj('BenchFrame',bm,steel,False); bv=sobj.modifiers.new('bv','BEVEL'); bv.width=0.006; bv.segments=2
        print('bench built floor',round(floor,3),'pad top',round(fz,3))
        print('joints sh',np.round(Pp('Lup',J['Lsh']),3),'el',np.round(elL,3),'wr',np.round(wrL,3),'grip',np.round(gL,3),'hd',np.round(Pp('head',J['hd']),3))
    bpy.context.view_layer.update()
# camera
mins=[1e9]*3; maxs=[-1e9]*3
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    if ob.name.startswith('Hair') or ob.hide_render: continue
    for c in ob.bound_box:
        w=ob.matrix_world@mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
print('bounds',mins,maxs)
cx=(mins[0]+maxs[0])/2; cy=(mins[1]+maxs[1])/2; cz=(mins[2]+maxs[2])/2; hgt=maxs[2]-mins[2]
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=hgt*1.06
co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
AZ={'front':0,'back':180,'side':90,'34':35}.get(VIEW,0); _a=math.radians(AZ)
co.location=(cx+3*math.sin(_a),cy-3*math.cos(_a),cz); co.rotation_euler=(math.radians(90),0,_a)
if globals().get('CAM'):
    CA=CAM; mins=[1e9]*3; maxs=[-1e9]*3
    for ob in bpy.data.objects:
        if ob.type!='MESH' or ob.hide_render: continue
        for c_ in ob.bound_box:
            w_=ob.matrix_world@mathutils.Vector(c_)
            for i in range(3): mins[i]=min(mins[i],w_[i]); maxs[i]=max(maxs[i],w_[i])
    ctr=mathutils.Vector([(a+b)/2 for a,b in zip(mins,maxs)])+mathutils.Vector(CA.get('off',(0,0,0)))
    rad=0.5*math.sqrt(sum((b-a)**2 for a,b in zip(mins,maxs)))
    if CA.get('tgt'):
        _to=bpy.data.objects.get(CA['tgt']); _bb=[_to.matrix_world@mathutils.Vector(c_) for c_ in _to.bound_box]
        ctr=sum(_bb,mathutils.Vector())/8+mathutils.Vector(CA.get('off',(0,0,0))); rad=CA.get('rad',0.12)
    cam.type='PERSP'; cam.lens=CA.get('lens',35); cam.sensor_fit='VERTICAL'; cam.sensor_height=24
    fov=2*math.atan(12/cam.lens); dist=rad/math.sin(fov/2)*CA.get('zoom',1.0)
    az=math.radians(CA['az']); el=math.radians(CA['el'])
    dvec=mathutils.Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
    co.location=ctr+dvec*dist
    q=(-dvec).to_track_quat('-Z','Y'); co.rotation_euler=(q.to_matrix()@mathutils.Matrix.Rotation(math.radians(CA.get('roll',0)),3,'Z')).to_euler()
    cam.clip_end=100; print('CAMDBG',tuple(round(x,3) for x in mins),tuple(round(x,3) for x in maxs),tuple(round(x,3) for x in co.location),round(dist,3))
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.device='CPU'
sc.render.resolution_x,sc.render.resolution_y=globals().get('RES',(1200,2400))
sc.render.film_transparent=False
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin(hexc('#F4EFE6')); sc.world=w
sc.view_settings.view_transform='Standard'
sc.render.filepath=OUT
if globals().get('PROBE'):
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (0.05,0.09,-0.09):
        for z in (0.86,0.88,0.90):
            h=sc.ray_cast(dg,mathutils.Vector((x,3,z)),mathutils.Vector((0,-1,0)))
            print('PROBE',x,z,h[0],round(h[1].y,4),h[4].name if h[4] else None)
    raise SystemExit
import os
if globals().get('CAMS'):
    _hb=bpy.data.objects['HeadMerged']; _c0=sum([_hb.matrix_world@mathutils.Vector(c_) for c_ in _hb.bound_box],mathutils.Vector())/8
    sc.cycles.samples=6
    for _n,CA in CAMS.items():
        ctr=_c0+mathutils.Vector(CA.get('off',(0,0,0))); cam.lens=CA['lens']; fov=2*math.atan(12/cam.lens); dist=CA['rad']/math.sin(fov/2)
        az=math.radians(CA['az']); el=math.radians(CA['el']); dvec=mathutils.Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
        co.location=ctr+dvec*dist; q=(-dvec).to_track_quat('-Z','Y'); co.rotation_euler=(q.to_matrix()@mathutils.Matrix.Rotation(math.radians(CA.get('roll',0)),3,'Z')).to_euler()
        sc.render.filepath=os.path.abspath('/tmp/cam_%s.png'%_n); bpy.ops.render.render(write_still=True)
    raise SystemExit
if globals().get('SAVEB'): import os; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVEB))
t=time.time(); bpy.ops.render.render(write_still=True); print('render',time.time()-t)

# ID pass
meshes=[o for o in bpy.data.objects if o.type=='MESH']
import json; json.dump([o.get('name',o.name) for o in meshes],open(OUT.replace('.png','_ids.json'),'w'))
for i,ob in enumerate(meshes,1):
    m=bpy.data.materials.new('id%d'%i); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    c=lin((((i&31)*8+4)/255,(((i>>5)&31)*8+4)/255,(((i>>10)&31)*8+4)/255))
    em.inputs['Color'].default_value=c; nt.links.new(em.outputs[0],o.inputs[0])
    m2=bpy.data.materials.new('idol%d'%i); m2.use_nodes=True; n2=m2.node_tree; n2.nodes.clear()
    o2=n2.nodes.new('ShaderNodeOutputMaterial'); e2=n2.nodes.new('ShaderNodeEmission'); e2.inputs['Color'].default_value=c
    t2=n2.nodes.new('ShaderNodeBsdfTransparent'); x2=n2.nodes.new('ShaderNodeMixShader'); g2=n2.nodes.new('ShaderNodeNewGeometry')
    n2.links.new(g2.outputs['Backfacing'],x2.inputs[0]); n2.links.new(e2.outputs[0],x2.inputs[1]); n2.links.new(t2.outputs[0],x2.inputs[2]); n2.links.new(x2.outputs[0],o2.inputs[0])
    _had=[sl.material for sl in ob.material_slots]
    ob.data.materials.clear(); ob.data.materials.append(m)
    for _mm in _had[1:]: ob.data.materials.append(m2 if _mm==ol else m)
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.cycles.samples=1; sc.cycles.filter_width=0.01; sc.cycles.max_bounces=0
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.color_depth='8'
sc.render.filepath=OUT.replace('.png','_id.png')
bpy.ops.render.render(write_still=True); print('idpass done')
# normal pass
nm=bpy.data.materials.new('nrm'); nm.use_nodes=True; nt=nm.node_tree; nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); g=nt.nodes.new('ShaderNodeNewGeometry')
ma=nt.nodes.new('ShaderNodeVectorMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=(0.5,0.5,0.5); ma.inputs[2].default_value=(0.5,0.5,0.5)
nt.links.new(g.outputs['Normal'],ma.inputs[0]); nt.links.new(ma.outputs[0],em.inputs['Color']); nt.links.new(em.outputs[0],o.inputs[0])
for ob in meshes:
    ob.data.materials.clear(); ob.data.materials.append(nm)
sc.view_settings.view_transform='Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
sc.cycles.samples=8; sc.cycles.filter_width=1.0
sc.render.filepath=OUT.replace('.png','_n.png'); bpy.ops.render.render(write_still=True); print('npass done')
