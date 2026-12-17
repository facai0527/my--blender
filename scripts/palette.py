"""07 color blocking: material regions and deformation-following surface coordinates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *

def rgb(s):
    v=np.array(list(bytes.fromhex(s)),float)/255.
    return tuple(np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4))+(1.,)
def link(a,b):
    b.node.id_data.links.new(a,b)
def put(x,s):
    if isinstance(x,bpy.types.NodeSocket):link(x,s)
    else:s.default_value=rgb(x) if isinstance(x,str) else x
class Graph:
    def __init__(self,m):
        self.m=m
        self.nodes=m.node_tree.nodes
        self.b=self.nodes.get('Principled BSDF')
    def node(self,kind,title):
        n=self.nodes.new('ShaderNode'+kind)
        n.label=title;n.width=182
        return n
    def input(self,s,x):put(x,self.b.inputs[s])
    def att(self,name,typ='Fac'):
        a=self.node('Attribute',name)
        a.attribute_name=name
        return a.outputs[typ]
    def mix(self,title,k,lo,hi,kind='MIX'):
        a=self.node('MixRGB',title)
        a.blend_type=kind
        for s,v in zip(a.inputs,(k,lo,hi)):put(v,s)
        return a.outputs[0]
    def op(self,op,x,y=None,title=None):
        a=self.node('Math',title or op)
        a.operation=op;put(x,a.inputs[0])
        if y is not None:put(y,a.inputs[1])
        return a.outputs[0]
    def ramp(self,title,x,lo,hi,cols=('000000','ffffff')):
        a=self.node('ValToRGB',title);a.width=216
        put(x,a.inputs[0])
        for i,(pos,c) in enumerate(zip((lo,hi),cols)):
            e=a.color_ramp.elements[i];e.position=pos;e.color=rgb(c) if isinstance(c,str) else (c,c,c,1.)
        a.color_ramp.interpolation='EASE'
        return a.outputs[0]
    def arrange(self):
        # Left-to-right longest path ordering, one column per dependency layer.
        depth={}
        def visit(n,d):
            if n in depth and depth[n]>=d:return
            depth[n]=d
            for s in n.inputs:
                for e in s.links:visit(e.from_node,d+1)
        visit(self.nodes.get('Material Output'),0)
        widths={d:0 for d in depth.values()}
        totals=widths.copy()
        def height(n):
            return {'TEX_NOISE':555,'BSDF_PRINCIPLED':690,'VALTORGB':340,'BUMP':320,'TEX_COORD':385,
                    'TEX_VORONOI':510,'MIX_RGB':265,'TEX_WAVE':500,'VECT_MATH':300,'ATTRIBUTE':250}.get(n.type,225)
        for n,d in depth.items():totals[d]+=height(n)
        for n,d in depth.items():
            n.location=(340-310*d,totals[d]/2-widths[d]);widths[d]+=height(n)
            n.select=False
        self.b.width=265

pal={
'01 Skin • apricot':('f8b487',.62),'02 Skin • ear':('ef9a72',.6),'03 Skin • nail':('f6c1a0',.47),
'04 Eye • warm ivory':('e1d3c0',.36),'05 Hair • espresso':('302329',.58),'06 Hair • underlayer':('24191b',.68),
'07 Frame • carbon':('1c1a1b',.33),'08 Lens • smoked':('111218',.135),'09 Rivet • nickel':('d7d4c7',.28,.88),
'10 Denim • wash':('809db8',.83),'11 Denim • trouser':('57728e',.85),'12 Thread • wheat':('efc085',.69),
'13 Tack • pewter':('b9b6af',.43,.69),'14 Cotton • henley':('f9eddc',.82),'15 Shoe • biscuit':('eadbc9',.64),
'16 Rubber • gum':('ded2c0',.77),'17 Lace • vanilla':('fff6e8',.8),'18 Seam • wash':('85a1ba',.8),
'19 Seam • trouser':('5e7a95',.83),'20 Brow • umber':('362124',.62)}
names=list(pal)
def mat(i):return bpy.data.materials[names[i-1]]
def family(o):
    a=o.name
    if a.startswith(('Anatomy','Lids')):return 1
    if a.startswith('Ear'):return 2
    if a.startswith('Nail'):return 3
    if a.startswith('Eye'):return 4
    if a.startswith('Brow'):return 20
    if 'lock_id' in o:return 5
    if a.startswith('Hair'):return 6
    if a.startswith('Shades'):
        if 'lens' in a:return 8
        if 'rivet' in a or 'hinge' in a:return 9
        return 7
    if a.startswith('Knit'):return 14
    if a.startswith('Shoe'):
        if any(x in a for x in ('outsole','foxing')):return 16
        if any(x in a for x in ('lace','eyelet')):return 17
        return 15
    if any(x in a for x in ('stud','tack')):return 13
    if 'buttonhole' in a:return 12
    pants=a.startswith(('Jeans','Patch'))
    if any(x in a for x in ('piping','fell seam','pocket hem','side stitch','upper seam','yoke welt','binding','perimeter','bound edge',
                              'Cuff | seam','armscye','Shoulder | seam','hem seam','seam cord','Patch |','fly seam','slant pocket')):
        return 19 if pants else 18
    return 11 if pants else 10
def prepare(o,i):
    p=pts(o)
    x,y,t=p.T
    if i==1:
        f=smooth((741-y)/25)
        c=210-.0023*x**2-.32*G((x-9)/6)-1.01*G((x-21.5)/6.5)
        upper=(6.5+1.82*G((x-6)/4.6))*smooth((26-x)/16)
        lower=9.35*smooth((26-x)/19)
        lip=smooth((t-c+upper+1.32)/2.6)*smooth((c+lower+1.3-t)/2.6)*smooth((24-x)/4)*f
        slit=G((t-c)/1.07)*smooth((24-x)/3)*f
        flush=(.46*G((x-36)/17.5)*G((t-188)/15)+.66*G(x/17)*G((t-181)/12))*f
        flush+=.14*G((t-617)/32)*smooth((x-140)/20)
        attr(o,'Blush',flush)
        attr(o,'Vermilion',lip)
        attr(o,'Smile line',slit)
    if i==5:
        # A continuous, seam-free cylinder field, measured along the original 20-sided rings.
        rings=p.reshape(-1,20,3)
        centers=rings.mean(1)
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
        phase=np.arange(20)*math.tau/20
        u=np.tile(phase,len(rings))
        attr(o,'Curl coordinates',np.column_stack((np.sin(u)*.011,np.cos(u)*.011,np.repeat(dist,20)*.001)))
    if i in (18,19):
        assert len(p)%8==0,o.name
        centers=p.reshape(-1,8,3).mean(1)
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
        attr(o,'Seam length',np.repeat(dist/980,8))
        start={'Shoulder':.42,'Chest':.76,'Back':.66,'Collar':.75}.get(o.name.split(' ')[0],1.)
        attr(o,'Thread gauge',np.full(len(p),start))
    if i in (10,11):
        # Boundary distance mask from the garment control grid, not from a camera projection.
        counts={}
        for poly in o.data.polygons:
            for ed in poly.edge_keys:counts[ed]=counts.get(ed,0)+1
        edge=np.zeros(len(p))
        for (a,b),n in counts.items():
            if n==1 and max(abs(x[a]),abs(x[b]))>.05:edge[a]=edge[b]=1
        if i==11:edge=np.maximum(edge,.66*G((t-750)/41)*smooth((765-y)/41)+.32*G((t-913)/24))
        attr(o,'Wash map',edge)
def build():
    for i,(name,values) in enumerate(pal.items(),1):
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=rgb(values[0]);m.roughness=values[1]
        g=Graph(m)
        g.input('Roughness',values[1])
        g.input('Specular IOR Level',.31 if i not in (7,8,9,13) else .5)
        g.input('Metallic',values[2] if len(values)>2 else 0)
        col=values[0]
        if i==1:
            col=g.mix('01 | Cheek & tip warmth',g.att('Blush'),col,'ef7657')
            col=g.mix('02 | Lip tint',g.att('Vermilion'),col,'e4826c')
            col=g.mix('03 | Smile shadow',g.att('Smile line'),col,'863e36')
        if i==5:
            col=g.mix('Natural batch variation',g.node('ObjectInfo','Per lock').outputs['Random'],'251b1d','392b28')
        g.input('Base Color',col)
        g.arrange()
    for o in sc.objects:
        if o.type!='MESH':continue
        i=family(o)
        prepare(o,i)
        o.data.materials.clear();o.data.materials.append(mat(i))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='MATERIAL'
if __name__=='__main__':
    assert sc['pass_lookdev']=='61'
    setup()
    build()
    save('07_base_color')
    preview('face front right back right45 denim shoes',h=792,d=486,s=5)
