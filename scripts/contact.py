"""Physical contact audit with evaluated triangle BVHs, not object bounding boxes alone."""
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
objs=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    obj=o.evaluated_get(dg)
    M=np.asarray(obj.matrix_world)
    v=np.empty(len(obj.data.vertices)*3,np.float32)
    obj.data.vertices.foreach_get('co',v)
    p=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    tree=BVHTree.FromPolygons(p.tolist(),[f.vertices[:] for f in obj.data.polygons])
    objs.append((o.name,p.min(0),p.max(0),tree,p))
for name,l,h,tree,p in objs:
    d=1
    for other,lo,hi,bt,v in objs:
        if name==other or np.any(h+.006<lo) or np.any(l-.006>hi):continue
        if tree.overlap(bt):
            d=0
            break
        for q in p[::max(1,len(p)//128)]:
            hit=bt.find_nearest(q,d)
            if hit[0]!=None:d=hit[-1]
    if d>.00005:print('Gap:',name,round(d*980,3))
