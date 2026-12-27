# which finger each pixel belongs to + depth, so the finger lines come from the model and none go missing.  python3 handline.py out   (POSE_, CAM_, FIST, HS from env)
import sys,os; OUTP=os.path.abspath(sys.argv[1]); P_,C_=os.environ['POSE_'],os.environ['CAM_']; BOX=eval(os.environ.get('HBOX','(330,330,760,700)'))
src=open('shoot.py').read(); os.environ.pop('CUTARM',None); sys.argv=['shoot.py','/tmp/h3',P_,C_]; exec(src[:src.index("go('.png')")])
B_=bpy.data.objects['Body']; me=B_.data; nm={g.index:g.name for g in B_.vertex_groups}; FN=['thumb','index','middle','ring','little']; W_=np.zeros((len(me.vertices),12))
for v in me.vertices:
    for g in v.groups:
        n=nm[g.group]
        if n[0]=='L':
            for k,f in enumerate(FN):
                if n[1:-1]==f: W_[v.index,k+1]+=g.weight*(1 if n[-1]!='1' else .9); break
            else: W_[v.index,0]+=g.weight
        else: W_[v.index,0]+=g.weight
at=me.attributes.new('fid','FLOAT_COLOR','POINT'); c=np.zeros((len(W_),4),np.float32); c[:,3]=1
bpy_=c; w=W_[:,:6]; top=w.argmax(1); c[:,0]=(top)/8+.04; at.data.foreach_set('color',c.ravel())
for o in list(sc.objects):
    if o.type=='MESH' and o.name!='Body' or o.type=='LIGHT': o.hide_render=True
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=2240,1260,200; r.use_border=r.use_crop_to_border=True; X0,Y0,X1,Y1=BOX; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=X0/2240,X1/2240,1-Y1/1260,1-Y0/1260; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; sc.cycles.max_bounces=0; sc.cycles.samples=1; sc.cycles.filter_width=.01; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0,0,0,1)
def mat(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); em=t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0],o.inputs[0])
    if kind=='f': a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='fid'; t.links.new(a.outputs['Color'],em.inputs[0])
    else: g=t.nodes.new('ShaderNodeCameraData'); t.links.new(g.outputs['View Distance'],em.inputs[0])
    return m
for k in 'fz':
    me.materials.clear(); me.materials.append(mat(k)); me.polygons.foreach_set('material_index',np.zeros(len(me.polygons),np.int32)); r.filepath=OUTP+'_%s.png'%k; bpy.ops.render.render(write_still=True)
import json; json.dump(BOX,open(OUTP+'.json','w'))
