import bpy,sys,re,json,numpy as np
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
dg=bpy.context.evaluated_depsgraph_get()
# Os : maillage évalué (modificateurs appliqués). Ethmoïde = 6 booléens, processus xiphoïde = moitié + miroir, cartilages = subdivision.
EVAL={'BOOLEAN','MIRROR','SUBSURF'}
COLS={'1: Skeletal system':'bone','3: Joints':'joint','4: Muscular system':'muscle','2: Muscular insertions':'ins'}
names=[];kinds=[];vo=[];fo=[];Vs=[];Fs=[];Ms=[];mats=[];nv=0;nf=0
MI={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=re.search(r'\.([a-z0-9]+)$',o.name); suf=m.group(1) if m else ''
    kind=next((COLS[c.name] for c in o.users_collection if c.name in COLS),None)
    if not kind: continue
    if kind=='ins':
        if not suf.endswith('r') and suf not in ('o','e'): continue
    elif suf not in ('r',''): continue
    ev=None
    if kind=='bone' and any(md.type in EVAL and md.show_viewport for md in o.modifiers):
        ev=o.evaluated_get(dg); me=ev.to_mesh()
    else: me=o.data
    n=len(me.vertices)
    if n==0:
        if ev: ev.to_mesh_clear()
        continue
    me.calc_loop_triangles()
    co=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    mw=np.array(o.matrix_world,dtype=np.float64); co=(co@mw[:3,:3].T+mw[:3,3]).astype(np.float32)
    t=np.empty(len(me.loop_triangles)*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',t)
    mi=np.empty(len(me.loop_triangles),dtype=np.int32); me.loop_triangles.foreach_get('material_index',mi)
    slot=[ (s.material.name if s.material else '') for s in o.material_slots]
    mnames=[]
    for s in slot:
        if s not in MI: MI[s]=len(MI)
        mnames.append(MI[s])
    gm=np.array(mnames if mnames else [0],dtype=np.int32)[np.clip(mi,0,max(len(mnames)-1,0))]
    if ev: ev.to_mesh_clear()
    names.append(o.name);kinds.append(kind);vo.append(nv);fo.append(nf);Vs.append(co);Fs.append(t.reshape(-1,3));Ms.append(gm);nv+=n;nf+=len(t)//3
np.savez_compressed(out,V=np.concatenate(Vs),F=np.concatenate(Fs),M=np.concatenate(Ms),vo=np.array(vo),fo=np.array(fo),vn=np.array([len(v) for v in Vs]),fn=np.array([len(f) for f in Fs]))
json.dump({'names':names,'kinds':kinds,'mats':sorted(MI,key=MI.get)},open(out+'.json','w'))
print('objects',len(names),'verts',nv,'tris',nf,'materials',len(MI))
