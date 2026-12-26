# clean anime hair: about sixty big tapered locks laid by hand in rows, instead of hundreds of shards. python3 10_hair.py (safe to run again)
import bpy,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); H=bpy.data.objects['Hair']; B=bpy.data.objects['Body']; r=np.random.RandomState(11)
C=np.array([0,-.004,1.632]); RA=np.array([.0925,.119,.108]); V=[];F=[];LK=[]; PO=np.array([.06,.40,.92]); PO/=np.linalg.norm(PO)      # PO: the crown, a little back and off centre
def lock(tip,w,swirl=0.,lay=.0,flick=.35,root=.10,thick=.34):          # every lock starts at the crown, lies along the head and lets go near its tip
    tip=np.array(tip,float); q=tip-C; td=q/np.linalg.norm(q); om=np.arccos(np.clip(td@PO,-1,1)); side=np.cross(PO,td); side/=np.linalg.norm(side)+1e-9; S=16; base=len(V); pts=[]
    for i in range(S+1):
        t=root+(1-root)*i/S; d=(np.sin((1-t)*om)*PO+np.sin(t*om)*td)/np.sin(om); d=d+side*swirl*np.sin(np.pi*t)*.55; d/=np.linalg.norm(d); rs=1/np.sqrt(((d/RA)**2).sum()); f=np.clip((t-(1-flick))/flick,0,1)**1.7; pts.append(C+d*((rs+.004+lay*np.sin(np.pi*min(t*.8,.5)))*(1-f)+np.linalg.norm(q)*f))
    pts=np.array(pts); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    for i in range(S+1):
        u=i/S; q=w*np.interp(u,[0,.15,.45,.68,.86,1],[.30,.62,1.,.78,.40,0]); o=pts[i]-C; o-=T[i]*(o@T[i]); o/=np.linalg.norm(o)+1e-9; s=np.cross(T[i],o)
        if i==S: V.append(pts[i]); break
        for x,y in((-.5,0),(-.12,.8),(.22,.55),(.5,0),(0,-.4)): V.append(pts[i]+s*x*q+o*y*q*thick)
    for i in range(S-1):
        for j in range(5): a,b=base+i*5+j,base+i*5+(j+1)%5; F.append((a,b,b+5,a+5))
    e=base+(S-1)*5; [F.append((e+j,e+(j+1)%5,base+S*5)) for j in range(5)]; F.append(tuple(base+j for j in range(4,-1,-1))); LK.extend([lock.n]*(len(F)-len(LK))); lock.n+=1
lock.n=1; J=lambda s:r.uniform(-s,s); pol=lambda az,o,z:(np.sin(np.radians(az))*o,-np.cos(np.radians(az))*o*1.04+.002,z)
# under layer: nape and round the ears
for az,o,z,w in((106,.106,1.578,.040),(122,.112,1.556,.044),(139,.113,1.566,.044),(156,.116,1.538,.048),(174,.117,1.553,.046),(192,.117,1.533,.048),(209,.115,1.560,.044),(226,.113,1.546,.046),(242,.110,1.568,.042),(256,.106,1.582,.040)): lock(pol(az,o,z),w,.10+J(.05),0,.30)
for s in(1,-1): lock((s*.0945,-.060,1.550+(s>0)*.008),.030,s*.05,0,.25); lock((s*.101,-.030,1.590),.040,s*.05,.002,.30); lock((s*.106,.006,1.598),.042,s*.04,.002,.30)
# fringe, swept to one side, open over both eyes
for tip,w,sw in(((-.079,-.108,1.575),.040,-.06),((-.056,-.129,1.602),.040,-.14),((-.033,-.137,1.598),.036,-.16),((-.003,-.142,1.572),.048,-.20),((.026,-.139,1.603),.036,-.10),((.052,-.130,1.600),.042,-.12),((.080,-.108,1.568),.040,-.02)): lock(tip,w,sw,.004,.30)
# middle layer: uneven spikes that lift off the outline
for az,o,z,w,f in((-58,.128,1.622,.050,.40),(-83,.140,1.640,.054,.42),(-108,.137,1.612,.056,.40),(-132,.152,1.636,.058,.42),(-155,.150,1.600,.058,.40),(-178,.166,1.628,.060,.42),(160,.153,1.604,.058,.40),(136,.155,1.642,.060,.42),(112,.140,1.616,.056,.40),(86,.146,1.648,.056,.42),(60,.129,1.626,.050,.40)): lock(pol(az,o,z),w,.16+J(.08),.008,f)
for tip,w,sw in(((-.045,-.150,1.640),.044,-.22),((.012,-.153,1.632),.048,-.26),((.060,-.143,1.644),.044,-.18)): lock(tip,w,sw,.010,.34)
# top layer: long, few, each one different
for az,o,z,w,f,l_ in((-40,.150,1.688,.052,.46,.016),(-72,.158,1.706,.056,.46,.016),(-118,.150,1.690,.058,.44,.016),(-160,.160,1.700,.060,.46,.016),(150,.170,1.688,.062,.46,.016),(104,.158,1.716,.058,.46,.016),(68,.150,1.690,.054,.44,.016),(30,.148,1.700,.052,.44,.016),(-8,.146,1.694,.050,.44,.016)): lock(pol(az,o,z),w,.20+J(.10) if abs(az)>45 else -.26+J(.05),l_,f,.06)
for tip,w,sw in(((-.092,.020,1.764),.046,.25),((.046,-.070,1.768),.044,-.20),((.104,.056,1.758),.048,.22),((-.024,.140,1.752),.052,.18)): lock(tip,w,sw,.020,.62,.0)      # a few strands standing up at the crown
V=np.array(V); m=bpy.data.meshes.new('Hair'); 
# scalp under the locks, lifted off his own head so no skin shows between them
bv=np.array([v.co for v in B.data.vertices]); names=[str(q) for q in B['muscles']]; hl=[names.index('HeadMerged')]; at=np.empty(len(B.data.polygons),int); B.data.attributes['muscle'].data.foreach_get('value',at); nr=np.array([v.normal for v in B.data.vertices]); line=lambda p:np.interp(p[1],[-.12,-.095,-.06,-.01,.05,.09],[1.690,1.676,1.640,1.622,1.590,1.572]); used={}; cf=[]
for p in B.data.polygons:
    vs=list(p.vertices)
    if bv[vs,2].min()>1.55 and at[p.index] in hl and all(bv[i,2]>line(bv[i]) for i in vs): cf.append([used.setdefault(i,len(used)) for i in vs])
cv=np.array([bv[i]+nr[i]*.0045 for i in used]); n0=len(V); allV=np.vstack([V,cv]); allF=F+[tuple(q+n0 for q in f) for f in cf]; m.from_pydata(allV.tolist(),[],allF); m.update()
at_=m.attributes.new('lock','INT','FACE'); at_.data.foreach_set('value',np.array(LK+[0]*len(cf),np.int32)); mt=H.data.materials[0]; H.vertex_groups.clear(); H.data=m; m.materials.append(mt); g=H.vertex_groups.new(name='head'); g.add(list(range(len(allV))),1.,'REPLACE')
import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(m)
for p in m.polygons: p.use_smooth=False
print('locks',lock.n-1,'faces',len(allF)); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/golden_guy.blend',compress=True)
