# every visible piece of the old anatomy model -> plain arrays
import bpy,numpy as np,pickle
bpy.ops.wm.open_mainfile(filepath='rest6.blend'); dg=bpy.context.evaluated_depsgraph_get(); out=[]; hb={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=str(o.get('name',o.name)); M=np.array(o.matrix_world)
    if any(k in n for k in('halanx of','etacarpal')) and not any(k in n for k in('foot','toe')):
        c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; 
        if len(c): hb[n]=c
    if o.hide_render: continue
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    F=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',F); e.to_mesh_clear()
    if len(F): out.append((n,V.astype(np.float32),F.reshape(-1,3)))
pickle.dump((out,hb),open('parts.pkl','wb')); print(len(out),len(hb))
