"""Independent review of a reopened look-development scene. No edits or saves."""
import bpy,bmesh,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
print('Reading',bpy.data.filepath,scene.get('pass_lookdev'))
objects=[o for o in scene.objects if o.type=='MESH' and o.parent is not None]
materials={m for o in objects for m in o.data.materials}
print('Character objects',len(objects),'materials',len(materials),'nodes',sum(len(m.node_tree.nodes) for m in materials))
print('Cameras/lights',Counter(o.type for o in scene.objects))
print('Images',[(i.name,i.filepath) for i in bpy.data.images if i.type=='IMAGE'])
print('Actions',len(bpy.data.actions),'modifiers',Counter(m.type for o in objects for m in o.modifiers))
print('Keys',sum(o.data.shape_keys!=None for o in objects))
data=[]
errors=[]
faces=0
for o in objects:
    eo=o.evaluated_get(dg)
    d=eo.data
    if not d.materials:errors.append((o.name,'missing shader'))
    bm=bmesh.new()
    bm.from_mesh(d)
    bm.transform(eo.matrix_world)
    if any(not e.is_manifold for e in bm.edges):errors.append((o.name,'non-manifold'))
    if bm.calc_volume(signed=True)<0:errors.append((o.name,'flipped volume'))
    faces+=len(bm.faces)
    coords=np.asarray([v.co[:] for v in bm.verts])
    tree=BVHTree.FromBMesh(bm)
    data.append((o.name,tree,coords.min(0),coords.max(0),coords))
    bm.free()
print('Geometry flags',errors,'evaluated faces',faces)
lo=np.min([i[2] for i in data],axis=0)
hi=np.max([i[3] for i in data],axis=0)
print('Sizes XYZ, base Z',hi-lo,lo[2])
near=[]
for name,a,L,H,p in data:
    dist=1.
    for other,b,l,h,q in data:
        if name==other or np.any(h+.006<L) or np.any(l-.006>H):continue
        if a.overlap(b):
            dist=0
            break
        for v in p[::max(1,len(p)//150)]:
            hit=b.find_nearest(v,dist)
            if hit[0] is not None:dist=hit[-1]
    if dist>.00005:near.append((name,round(dist*1000,3)))
print('Contact suspects mm',near)
for m in sorted(materials,key=lambda m:m.name):
    assert m.use_nodes and m.node_tree.nodes['Material Output'].inputs[0].is_linked,m.name
    print(m.name,len(m.node_tree.nodes))
