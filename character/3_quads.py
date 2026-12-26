# clean even quads that follow the form, then snapped back onto the fused skin
import bpy,numpy as np,sys,time
bpy.ops.wm.read_factory_settings(use_empty=True); d=np.load('skin_lo.npz'); me=bpy.data.meshes.new('Body'); me.from_pydata(d['V'].tolist(),[],d['F'].tolist()); o=bpy.data.objects.new('Body',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
src=o.copy(); src.data=me.copy(); bpy.context.scene.collection.objects.link(src); src.select_set(False)
D=np.load('skin_raw.npz'); sm=bpy.data.meshes.new('s'); sm.from_pydata(D['V'].tolist(),[],D['F'].tolist()); src.data=sm; t=time.time(); o.data.transform(__import__('mathutils').Matrix.Scale(100,4))
r=bpy.ops.object.quadriflow_remesh(target_faces=int(sys.argv[1]),use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,smooth_normals=False,seed=1); o.data.transform(__import__('mathutils').Matrix.Scale(.01,4)); print(r,len(o.data.polygons),time.time()-t)
s=o.modifiers.new('w','SHRINKWRAP'); s.target=src; s.wrap_method='NEAREST_SURFACEPOINT'; bpy.ops.object.modifier_apply(modifier='w')
for p in o.data.polygons: p.use_smooth=True
import bmesh; b=bmesh.new(); b.from_mesh(o.data)                       # cut down the middle, keep the left half, mirror it: identical sides and a dead straight centre line
for v in b.verts:
    if abs(v.co.x)<.0016: v.co.x=0
bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True)
for v in b.verts:
    if abs(v.co.x)<1e-4: v.co.x=0
bmesh.ops.dissolve_degenerate(b,edges=b.edges[:],dist=2e-4); bmesh.ops.delete(b,geom=[f for f in b.faces if all(abs(v.co.x)<1e-4 for v in f.verts)],context='FACES')
for _ in range(6):                                                                     # any border away from the centre line is a tiny leftover hole: close it
    h=[e for e in b.edges if len(e.link_faces)==1 and max(abs(v.co.x) for v in e.verts)>1e-4]
    if not h: break
    vs={v for e in h for v in e.verts}
    for v in vs:
        if abs(v.co.x)<.004: v.co.x=0
    bmesh.ops.holes_fill(b,edges=[e for e in b.edges if len(e.link_faces)==1 and max(abs(v.co.x) for v in e.verts)>1e-4],sides=12)
bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
b.to_mesh(o.data); b.free(); m=o.modifiers.new('m','MIRROR'); m.use_clip=True; m.merge_threshold=1e-5; bpy.ops.object.modifier_apply(modifier='m')
b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if len(e.link_faces)==1],sides=12); b.to_mesh(o.data); print('edge faces',[(len(e.link_faces),[round(x,4) for x in e.verts[0].co]) for e in b.edges if len(e.link_faces)!=2][:6]); print('open edges',sum(len(e.link_faces)!=2 for e in b.edges),'quads',sum(len(f.verts)==4 for f in b.faces),'/',len(b.faces)); 
seen=set(); isl=0
for v in b.verts:
    if v.index in seen: continue
    isl+=1; st=[v]; seen.add(v.index)
    while st:
        for e in st.pop().link_edges:
            for w in e.verts:
                if w.index not in seen: seen.add(w.index); st.append(w)
print('islands',isl); b.free()
bpy.data.objects.remove(src); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/yt/b3d/rig/skin.blend')
