import bpy,sys,re,json,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
out={}
for o in bpy.data.objects:
    if o.type!='MESH' or not any(c.name=='1: Skeletal system' for c in o.users_collection): continue
    m=re.search(r'\.([a-z0-9]+)$',o.name); suf=m.group(1) if m else ''
    if suf not in ('i','j','g'): continue
    me=o.data; n=len(me.vertices)
    if not n: continue
    co=np.empty(n*3,dtype=np.float64); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    mw=np.array(o.matrix_world); co=co@mw[:3,:3].T+mw[:3,3]
    out[o.name]=[co.mean(0).tolist(),co.min(0).tolist(),co.max(0).tolist(),n]
json.dump(out,open(sys.argv[-1],'w'))
print(len(out))
