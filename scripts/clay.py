"""Pixel-space surface tools. No imported geometry, image planes or UV textures."""
import bpy,bmesh,math,sys,json
from math import pi,sin,cos,sqrt,exp,atan2,radians,tau
from mathutils import Vector,Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=json.loads((ROOT/'parts.json').read_text(encoding='utf8'))
S=1/980
V=Vector
def xyz(p): return V((p[0],p[1]-766,1003-p[2]))*S
def ga(u):return exp(-u*u)
def mix(a,b,t): return a+(b-a)*t
def clamp(t):return min(1,max(0,t))
def ease(t):
    t=clamp(t)
    return t*t*(3-2*t)
def sp(x,p):return math.copysign(abs(x)**p,x)
def interp(data,x):
    if x<=data[0][0]:return data[0][1:]
    for a,b in zip(data,data[1:]):
        if x<=b[0]:
            k=(x-a[0])/(b[0]-a[0])
            return [mix(u,v,k) for u,v in zip(a[1:],b[1:])]
    return data[-1][1:]
def spline(seq,n=4,closed=False):
    seq=[V(q) for q in seq]
    out=[]
    for i in range(len(seq) if closed else len(seq)-1):
        a=seq[i-1] if i or closed else seq[0]*2-seq[1]
        b,c=seq[i],seq[(i+1)%len(seq)]
        d=seq[(i+2)%len(seq)] if closed or i+2<len(seq) else c*2-b
        for k in range(n):
            f=k/n
            out.append(b+(c-a+(a*2-b*5+c*4-d+(3*(b-c)+d-a)*f)*f)*(.5*f))
    if not closed:out.append(seq[-1])
    return out
def sample(seq,n=4,closed=False):
    return list(zip(*(spline([(q[i],0) for q in seq],n,closed) for i in range(len(seq[0])))))
def rows(seq,n=4,closed=False):
    return [tuple(v.x for v in s) for s in sample(seq,n,closed)]

scene=bpy.context.scene
def group(name):
    global col
    col=bpy.data.collections.get(name)
    if not col:
        col=bpy.data.collections.new(name)
        scene.collection.children.link(col)
    return col
def reset(run):
    global mat,root,rev
    rev=run
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    group('00 | Studio')
    root=bpy.data.objects.new('ME | 1 m • sole origin',None)
    col.objects.link(root)
    root.empty_display_type='PLAIN_AXES'
    root.empty_display_size=.022
    root['height_reference_m']=1.
    mat=bpy.data.materials.new('Clay | neutral check only')
    mat.diffuse_color=(.52,.52,.52,1)
    mat.use_nodes=True
    b=mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(.52,.52,.52,1)
    b.inputs['Roughness'].default_value=.75
def mesh(name,vs,fs,mirror=False,sub=1,thick=0,bev=0,pivot=None,owner=None):
    data=bpy.data.meshes.new(name)
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    ob.parent=owner or root
    if pivot is None:pivot=vs[len(vs)//2]
    off=xyz(pivot)
    ob.location=off
    data.from_pydata([xyz(v)-off for v in vs],[],fs)
    data.update()
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if not thick and bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if mirror:
        m=ob.modifiers.new('Bilateral | X','MIRROR')
        m.mirror_object=owner or root
        m.use_clip=True
        m.merge_threshold=.000005
    if sub:
        m=ob.modifiers.new('Surface | Catmull-Clark','SUBSURF')
        m.levels=m.render_levels=sub
    if thick:
        m=ob.modifiers.new('Cut edge | thickness','SOLIDIFY')
        m.thickness=thick*S
        m.offset=0
        m.use_even_offset=False
    if bev:
        m=ob.modifiers.new('Rolled edge','BEVEL')
        m.width=bev*S
        m.segments=3
        m.angle_limit=.61
    return ob
class Net:
    def __init__(self):self.verts=[]; self.faces=[]
    def line(self,pts):
        first=len(self.verts)
        self.verts.extend(pts)
        return list(range(first,len(self.verts)))
    def join(self,a,b,loop=True,skip=None):
        assert len(a)==len(b)
        for j in range(len(a) if loop else len(a)-1):
            if skip and j in skip:continue
            k=(j+1)%len(a)
            self.faces.append((a[j],a[k],b[k],b[j]))
    def surface(self,lines,loop=True,wrap=False,caps=False):
        grid=[self.line(l) for l in lines]
        for a,b in zip(grid,grid[1:]):self.join(a,b,loop)
        if wrap:self.join(grid[-1],grid[0],loop)
        if caps:self.faces.extend([grid[0],grid[-1]])
        return grid
    def finish(self,name,**kw):
        keep=sorted({i for f in self.faces for i in f})
        index={i:j for j,i in enumerate(keep)}
        return mesh(name,[self.verts[i] for i in keep],[[index[i] for i in f] for f in self.faces],**kw)
def surface(name,lines,loop=True,wrap=False,caps=False,**kw):
    g=Net()
    g.surface(lines,loop,wrap,caps)
    return g.finish(name,**kw)
def angles(n):return [tau*j/n for j in range(n)]
def loft(name,seq,n=32,shape=None,power=1,caps=True,**kw):
    def point(row,a):
        t,x,y,w,d=row[:5]
        v=V((x+w*sp(sin(a),power),y-d*sp(cos(a),power),t))
        return shape(v,a,row) if shape else v
    return surface(name,[[point(r,a) for a in angles(n)] for r in seq],caps=caps,**kw)
def oval(name,c,r,n=24,rot=None,**kw):
    lines=[]
    for j in range(1,n//2):
        a=j*tau/n
        line=[]
        for u in angles(n):
            d=V((sin(a)*sin(u)*r[0],-sin(a)*cos(u)*r[1],-cos(a)*r[2]))
            line.append(V(c)+(rot@d if rot else d))
        lines.append(line)
    return surface(name,lines,caps=True,pivot=c,**kw)
def axis(t,ref):
    v=t.cross(V(ref))
    if v.length<.0001:v=t.cross(V((.2,.5,.1)))
    return v.normalized()
def pipe(name,path,r=1,ref=(0,1,0),n=8,steps=3,closed=False,**kw):
    """Variable elliptic stock; fourth coordinate = half width, fifth = half thickness."""
    seq=rows(path,steps,closed) if steps>1 else path
    lines=[]
    for j,q in enumerate(seq):
        p=V(q[:3])
        t=(V(seq[(j+1)%len(seq)][:3]) if closed or j+1<len(seq) else p)-(V(seq[j-1][:3]) if j or closed else p)
        t.normalize()
        a=axis(t,ref)
        b=t.cross(a)
        u=q[3] if len(q)>3 else r
        v=q[4] if len(q)>4 else u
        lines.append([p+a*(max(.03,u)*sin(w))+b*(max(.03,v)*cos(w)) for w in angles(n)])
    return surface(name,lines,wrap=closed,caps=not closed,pivot=path[0],**kw)
