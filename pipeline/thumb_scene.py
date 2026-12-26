# hall + 3D words for the forearm thumbnail, seen through the same camera as the character. python3 thumb_scene.py -> ts_bg.png, ts_w1.png (WON'T), ts_w2.png (GROW)
import bpy,math,numpy as np,subprocess,os
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; F=908.4; PP=(1225,540); pos=Vector((.12,-.633,1.192)); look=Vector((-.055,-.216,1.418)); q=(look-pos).to_track_quat('-Z','Y'); Q=q.to_matrix()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=pos; co.rotation_euler=q.to_euler(); cam.lens=F*36/1920; cam.sensor_width=36; cam.shift_x=(960-PP[0])/1920; cam.clip_start=.01; cam.clip_end=200
at=lambda x,y,d:pos+Q@Vector(((x-PP[0])/F*d,-(y-PP[1])/F*d,-d))
hx=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5))+(1,)
def mat(n,c,r=.6,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=hx(c); b.inputs['Roughness'].default_value=r
    if em: b.inputs['Emission Color'].default_value=hx(c); b.inputs['Emission Strength'].default_value=em
    return m
fw=Vector((look-pos).to_2d()).normalized(); a=math.radians(-9); ay=Vector((fw.x*math.cos(a)-fw.y*math.sin(a),fw.x*math.sin(a)+fw.y*math.cos(a),0)); ax=Vector((ay.y,-ay.x,0)); R=Matrix((ax,ay,Vector((0,0,1)))).transposed().to_4x4(); R.translation=Vector((pos.x,pos.y,0)); hall=[]
def box(x,y,z,sx,sy,sz,m): bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.matrix_world=R@Matrix.Translation((x,y,z))@Matrix.Diagonal((sx,sy,sz,1)); o.data.materials.append(m); hall.append(o); return o
W_=mat('wall','#30343b',.8); C_=mat('ceil','#22252b',.7); B_=mat('beam','#14161a',.5); L_=mat('lamp','#ffe9cf',.5,3.2); G_=mat('glow','#8d949e',1,.55); K_=mat('iron','#0f1114',.35)
box(0,14,5.2,18,44,.2,C_); box(-7,14,2.6,.2,44,5.4,W_); box(7,14,2.6,.2,44,5.4,W_); box(0,14,-.1,18,44,.2,W_); box(0,34,2.6,18,.2,5.4,W_)
for i in range(13): y=.5+i*2.6; box(0,y,4.85,18,.22,.5,B_); [box(s*6.8,y,2.6,.35,.35,5.2,B_) for s in(-1,1)]
for x in(-4.6,-1.5,1.6,4.7):
    for i in range(12): box(x,1.8+i*2.6,4.5,.20,1.75,.07,L_); box(x,1.8+i*2.6,4.60,.34,1.9,.10,B_)
for s in(-1,1):                                                    # racks with bars down both sides
    for i in range(7):
        y=3.4+i*3.; [box(s*(5.0+dx),y+dy,1.35,.09,.09,2.7,K_) for dx in(0,1.1) for dy in(0,1.2)]; box(s*5.55,y,2.7,1.2,.09,.09,K_); box(s*5.55,y+1.2,2.7,1.2,.09,.09,K_); box(s*4.95,y+.6,1.55,.04,2.3,.04,K_)
        for dy in(-.35,1.55):
            bpy.ops.mesh.primitive_cylinder_add(radius=.23,depth=.16,vertices=32); o=bpy.context.object; o.matrix_world=R@Matrix.Translation((s*4.95,y+dy,1.55))@Matrix.Rotation(math.pi/2,4,'X'); o.data.materials.append(K_); hall.append(o)
f=[l.split(':')[0] for l in subprocess.run('fc-list',shell=True,capture_output=True,text=True).stdout.splitlines() if 'Anton' in l][0]; font=bpy.data.fonts.load(f)
def word(t,tl,bl,tr,d1,d2,m,ex):                                     # the word is a solid block; three corners pin it to the picture
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.font=font; c.size=1; c.extrude=ex; c.bevel_depth=.007; c.bevel_resolution=3; c.space_character=1.12; o=bpy.data.objects.new(t,c); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    V=np.array([v.co for v in o.data.vertices]); lo,hi=V.min(0),V.max(0); P0,P1,P2=at(*tl,d1),at(*bl,d1),at(*tr,d2); u,v=P2-P0,P0-P1; n=u.cross(v).normalized()
    if n.dot(pos-P0)<0: n=-n
    k=v.length/(hi[1]-lo[1]); n_=[p_.normal.z>.6 for p_ in o.data.polygons]
    for a_ in range(len(V)): s,t_=(V[a_,0]-lo[0])/(hi[0]-lo[0]),(V[a_,1]-lo[1])/(hi[1]-lo[1]); o.data.vertices[a_].co=P1+u*s+v*t_+n*((V[a_,2]-hi[2])*k)
    at_=o.data.attributes.new('uvw','FLOAT_VECTOR','POINT'); at_.data.foreach_set('vector',np.stack([(V[:,0]-lo[0])/(hi[0]-lo[0]),(V[:,1]-lo[1])/(hi[1]-lo[1]),V[:,2]],1).astype(np.float32).ravel()); o.data.materials.append(m[0]); o.data.materials.append(m[1]); [setattr(p_,'material_index',0 if n_[p_.index] else 1) for p_ in o.data.polygons]; o.data.update(); return o
def paint(n,f_):                                                     # face colour comes from a painted picture, mostly self-lit so it stays readable
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; b=N['Principled BSDF']; A=N.new('ShaderNodeAttribute'); A.attribute_name='uvw'; i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(f_)); i.extension='EXTEND'
    T.links.new(A.outputs['Vector'],i.inputs[0]); T.links.new(i.outputs[0],b.inputs['Base Color']); T.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.70; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; return m
bone=paint('bone','tx_bone.png'); mus=paint('muscle','tx_mus.png')
bs=mat('bone side','#6b5f55',.9); ms=mat('muscle side','#5a070b',.8)
w1=word("WON'T",(612,30),(612,412),(1262,108),2.2,3.45,(bone,bs),.10); w2=word('GROW',(34,556),(34,1050),(925,742),1.8,3.55,(mus,ms),.13)
def area(p,t,s,e,c): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=hx(c)[:3]; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
mid=at(700,560,2.6); area(at(500,-700,1.6),mid,1.2,22,'#fff0dd'); area(at(1500,500,2.0),mid,1.0,10,'#ffd2b0'); area(at(-300,1300,1.2),at(400,800,2.2),1.0,5,'#93a7c4')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.027,1)
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','40')); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.render.resolution_percentage=int(os.environ.get('PCT','100')); sc.view_settings.view_transform='Standard'
def go(n,hide,tr):
    for o in sc.collection.all_objects:
        if o.type=='MESH': o.visible_camera=o not in hide
    sc.render.film_transparent=tr; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.abspath('ts_%s.png'%n); bpy.ops.render.render(write_still=True)
go('bg',[w1,w2],False); go('w1',hall+[w2],True); go('w2',hall+[w1],True)
