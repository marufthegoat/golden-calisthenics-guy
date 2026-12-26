# real light for a shot: python3 light.py name POSE cam  -> name_l.png (sunlight with true cast shadows), name_ao.png (how deep in a crease each point is)
import sys,re
s=open('shoot.py').read(); i=s.index("go('.png')"); pre=s[:i]
exec(pre)
AZ_=math.radians(cam_ if isinstance(cam_,(int,float)) else cam_['az']); L=Matrix.Rotation(AZ_,3,'Z')@Vector((-.60,-.56,.62)).normalized()
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return m,t,t.nodes.new('ShaderNodeOutputMaterial')
O=[bpy.data.objects[n] for n in('Body','Shorts','Hair','Eyes')]
def use(m):
    for o in O: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',np.zeros(len(o.data.polygons),np.int32))
if sc.world and sc.world.node_tree: sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.view_settings.view_transform='Raw'; sc.cycles.use_denoising=False
m,t,o=mat('d'); d=t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); t.links.new(d.outputs[0],o.inputs[0]); use(m)
l=bpy.data.lights.new('sun','SUN'); l.energy=math.pi; l.angle=.01; lo=bpy.data.objects.new('sun',l); lo.rotation_euler=L.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(lo); sc.cycles.max_bounces=0; sc.cycles.samples=6; go('_l.png'); bpy.data.objects.remove(lo)
m,t,o=mat('a'); a=t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=12; a.inputs['Distance'].default_value=.07; e=t.nodes.new('ShaderNodeEmission'); t.links.new(a.outputs['AO'],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); use(m); sc.cycles.samples=6; go('_ao.png'); print('light',out)
