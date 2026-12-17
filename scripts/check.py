"""Read-back inspection in Blender. Collect evaluated bounds and open edges."""
import bpy,numpy as np,bmesh
from pathlib import Path
dg=bpy.context.evaluated_depsgraph_get()
def points(ob,data):
    buf=np.empty(len(data.vertices)*3,dtype=np.float32)
    data.vertices.foreach_get('co',buf)
    M=np.asarray(ob.matrix_world)
    return (buf.reshape(-1,3)@M[:3,:3].T+M[:3,3])*[980,980,-980]+[0,766,1003]
allpts=[]
parts={}
open_edges=[]
flipped=[]
count=0
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    eo=o.evaluated_get(dg)
    data=eo.data
    pts=points(eo,data)
    allpts.append(pts)
    key=o.users_collection[0].name
    parts.setdefault(key,[]).append(pts)
    count+=len(data.polygons)
    if pts[:,2].min()<25 or pts[:,2].max()>1002.9:print('Extreme',o.name,pts[:,2].min(),pts[:,2].max())
    bm=bmesh.new()
    bm.from_mesh(data)
    manifold=sum(not e.is_manifold for e in bm.edges)
    if manifold:open_edges.append((o.name,manifold))
    if bm.calc_volume(signed=True)<0:flipped.append(o.name)
    bm.free()
print('Non-manifold',open_edges,'negative volumes',flipped)
for k,l in sorted(parts.items()):
    p=np.concatenate(l)
    print(k,len(l),'min',p.min(0).round(2),'max',p.max(0).round(2))
p=np.concatenate(allpts)
print('evaluated faces',count,'height',np.ptp(p[:,2])/980,'images',[im.name for im in bpy.data.images])
for t in (55,115,145,180,205,236,260,305,355,410,460,495,525,550,601,654,750,880,960,996):
    q=p[(abs(p[:,2]-t)<2)&(p[:,0]>=0)]
    if len(q)==0:continue
    x=np.sort(q[:,0])
    print(t,[(round(float(i[0]),1),round(float(i[-1]),1)) for i in np.split(x,np.flatnonzero(np.diff(x)>8)+1) if len(i)],'y',q[:,1].min().round(1),q[:,1].max().round(1))
