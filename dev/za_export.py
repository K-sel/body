import bpy,sys,re,json,numpy as np
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
dg=bpy.context.evaluated_depsgraph_get()
COLS={'1: Skeletal system':'bone','3: Joints':'joint','4: Muscular system':'muscle'}
names=[];kinds=[];vo=[];fo=[];Vs=[];Fs=[];nv=0;nf=0
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=re.search(r'\.([a-z0-9]+)$',o.name); suf=m.group(1) if m else ''
    if suf not in ('r','l',''): continue
    kind=next((COLS[c.name] for c in o.users_collection if c.name in COLS),None)
    if not kind: continue
    oe=o.evaluated_get(dg); me=oe.to_mesh()
    me.calc_loop_triangles()
    n=len(me.vertices)
    if n==0: oe.to_mesh_clear(); continue
    co=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    mw=np.array(o.matrix_world,dtype=np.float64); co=(co@mw[:3,:3].T+mw[:3,3]).astype(np.float32)
    t=np.empty(len(me.loop_triangles)*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',t)
    oe.to_mesh_clear()
    names.append(o.name);kinds.append(kind);vo.append(nv);fo.append(nf);Vs.append(co);Fs.append(t.reshape(-1,3));nv+=n;nf+=len(t)//3
np.savez_compressed(out,V=np.concatenate(Vs),F=np.concatenate(Fs),vo=np.array(vo),fo=np.array(fo),vn=np.array([len(v) for v in Vs]),fn=np.array([len(f) for f in Fs]))
json.dump({'names':names,'kinds':kinds},open(out+'.json','w'))
print('objects',len(names),'verts',nv,'tris',nf)
