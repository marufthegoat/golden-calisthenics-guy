# quick clay preview: prev(list of (V,F,color), views[(az,el)], out)
import bpy,numpy as np,math
from mathutils import Vector
def prev(ms,views,out,ctr,size,res=420,lines=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    for V,F,c in ms:
        me=bpy.data.meshes.new('m'); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); m=bpy.data.materials.new('m'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; me.materials.append(m)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    l=bpy.data.lights.new('s','SUN'); l.energy=3; lo=bpy.data.objects.new('s',l); sc.collection.objects.link(lo); cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.type='ORTHO'; cd.ortho_scale=size; cd.clip_start=.001
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.cycles.max_bounces=2; sc.render.resolution_x=sc.render.resolution_y=res; ims=[]
    import cv2
    for i,(az,el) in enumerate(views):
        a,e=math.radians(az),math.radians(el); D=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); co.location=Vector(ctr)+D*3; q=(-D).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler(); lo.rotation_euler=((-D+Vector((0,0,-.8))+q@Vector((.6,0,0)))).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath='/tmp/pv.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread('/tmp/pv.png'))
    n=4; ims+= [np.zeros_like(ims[0])]*((-len(ims))%n); cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
def cyl(p,q,r,n=24):
    p,q=np.array(p,float),np.array(q,float); d=q-p; d/=np.linalg.norm(d); a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); t=np.linspace(0,2*np.pi,n,endpoint=False); c=np.cos(t)[:,None]*a*r+np.sin(t)[:,None]*b*r
    V=np.r_[p+c,q+c,[p],[q]]; F=[]
    for i in range(n): j=(i+1)%n; F+=[[i,j,n+j],[i,n+j,n+i],[2*n,j,i],[2*n+1,n+i,n+j]]
    return V,np.array(F)
