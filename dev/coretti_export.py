# Export du crâne de Mariano Coretti (yorick/GLSL.blend, CC BY 3.0) en npz : géométrie seule, scripts du .blend désactivés.
# Usage : python -I coretti_export.py -- GLSL.blend coretti.npz
import bpy,sys,json,numpy as np
bpy.context.preferences.filepaths.use_scripts_auto_execute=False
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2],load_ui=False,use_scripts=False)
out={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; n=len(me.vertices); me.calc_loop_triangles()
    co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    mw=np.array(o.matrix_world); co=co@mw[:3,:3].T+mw[:3,3]
    t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t)
    out[o.name]=(co.astype(np.float32),t.reshape(-1,3),[m.type for m in o.modifiers])
np.savez_compressed(sys.argv[-1],**{k+'|V':v[0] for k,v in out.items()},**{k+'|F':v[1] for k,v in out.items()})
for k,v in sorted(out.items()): print(k,len(v[0]),len(v[1]),v[2])
