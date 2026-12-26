# proves the controls work, then writes the version for other 3D apps
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='golden_guy.blend'); R=bpy.data.objects['Rig']; pb=R.pose.bones; up=lambda:(R.update_tag(),bpy.context.view_layer.update())
for own,t,tipb,mv in(('Lhand','Lhand_ik','Lhand',(-.05,-.25,.22)),('Lft','Lfoot_ik','Lft',(0,-.2,.25))):
    pb[own]['use_target']=1.; m=pb[t].matrix.copy(); m.translation+=__import__('mathutils').Vector(mv); pb[t].matrix=m; up(); w=np.array(pb[t].head[:]); print(own,'target miss mm',round(float(np.linalg.norm(np.array(pb[tipb].head[:])-w))*1000,1),'elbow/knee',[round(x,3) for x in pb['Llo' if own=='Lhand' else 'Lsn'].head[:]]); pb[own]['use_target']=0.; pb[t].matrix_basis.identity(); up()
B=bpy.data.objects['Body']; mw=[len([g for g in v.groups if g.group!=B.vertex_groups['under_shorts'].index]) for v in B.data.vertices]; print('max bones per point',max(mw),'none',mw.count(0)); V=np.array([v.co[:] for v in B.data.vertices]); from scipy.spatial import cKDTree; print('left/right mismatch mm',cKDTree(V).query(V*[-1,1,1])[0].max()*1000)
for i,n in enumerate(('mus','headmat')): B.data.materials[i].diffuse_color=(.79,.42,.02,1)
flat={'mus':(.79,.42,.02,1),'headmat':(.79,.42,.02,1),'hair':(.005,.006,.009,1),'shorts':(.008,.009,.012,1),'waistband':(.018,.02,.028,1),'eyewhite':(1,1,1,1)}
for k,c in flat.items():                                                     # plain colours: other apps cannot read the painted look
    m=bpy.data.materials[k]; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); p=t.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=.7; t.links.new(p.outputs[0],o.inputs[0])
bpy.ops.export_scene.gltf(filepath='golden_guy.glb',export_format='GLB',export_yup=True,export_skins=True,export_def_bones=False,export_animations=False,export_apply=False,use_selection=False); 
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='golden_guy.glb'); print('reopened:',[(o.name,o.type,len(o.data.bones) if o.type=='ARMATURE' else len(o.data.polygons)) for o in bpy.data.objects if o.type in('MESH','ARMATURE')])
