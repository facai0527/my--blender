"""Inspect the evaluated model in a new Blender process, never the build buffers."""
import sys,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from art_forms import *
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
o=find('Anatomy')
def box(o):
    ob=o.evaluated_get(dg)
    a=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get('co',a)
    M=np.array(ob.matrix_world)
    return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*[980,980,-980]+[0,766,1003]
p=box(o)
body=BVHTree.FromPolygons(p,[list(f.vertices) for f in o.evaluated_get(dg).data.polygons])
cam=bpy.data.objects['Test | B']
for y in (340,351,357):
    names=[]
    for x in range(194,227,2):
        p0=cam.matrix_world@Vector(((x-312)*cam.data.ortho_scale/624,(312-y)*cam.data.ortho_scale/624,0))
        dr=cam.matrix_world.to_3x3()@Vector((0,0,-1))
        ob=sc.ray_cast(dg,p0,dr)[4]
        names.append(ob.name.split('|')[-1].strip()[0:2] if ob else '--')
    print('45 degree lens: ac=rim co=lens sc=skin',y,' '.join(names))
verts=[];polys=[]
for piece in sc.objects:
    if piece.type=='MESH' and piece.users_collection[0].name[:3] in ('04a','04b','04c','04d','04e'):
        start=len(verts)
        verts.extend(box(piece))
        polys.extend([[i+start for i in f.vertices] for f in piece.evaluated_get(dg).data.polygons])
denim=BVHTree.FromPolygons(verts,polys)
print('Smile',smile().value,smile().slider_min,smile().slider_max)
print('Hair',sum('lock_id' in ob for ob in sc.objects),'camera',sc.camera.name,sc.camera.data.lens)
# Look for exposed skin on a conservative grid of head-on and raking rays.
for angle in (0,35,-35,65,-65,90,-90,180):
    a=math.radians(angle)
    dr=Vector((-math.sin(a),math.cos(a),0))
    dx=Vector((math.cos(a),math.sin(a),0))
    leaks=[]
    for z in range(312,528,4):
        for u in range(-210,211,4):
            from_pt=Vector((0,766,z))-dr*390+dx*u
            base=body.ray_cast(from_pt,dr)[3]
            if base is not None and (denim.ray_cast(from_pt,dr)[3] or 900)>base:leaks.append((u,z))
    print('Shirt & sleeve skin hits',angle,len(leaks),leaks[:3])
runpy.run_path(str(Path(__file__).with_name('audit_finish.py')))
