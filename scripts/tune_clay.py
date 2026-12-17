"""Neutral material response test, after viewing 80 close-ups."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from polymer import *
def node(i,label):return next(n for n in mat(i).node_tree.nodes if n.label==label)
def setting(i,label,s,value):put(value,node(i,label).inputs[s])
def dye(i,label,c1,c2):
    for el,c in zip(node(i,label).color_ramp.elements,(c1,c2)):
        el.color=rgb(c) if isinstance(c,str) else (c,c,c,1.)
def edit():
    for i in [1,2]:
        setting(i,'Soft grain','Strength',.165)
        setting(i,'Micro pigment • pigment',0,.305)
        setting(i,'02 • clay grain / 0.9 mm','Scale',1290.)
        dye(i,'Surface | roughness',.49,.656)
        g=Graph(mat(i))
        g.input('Subsurface Weight',.12 if i==1 else .19)
        g.input('Specular IOR Level',.30)
    setting(1,'01 | Cheek & tip warmth',1,'ffbd90')
    setting(1,'01 | Cheek & tip warmth',2,'fe7054')
    setting(1,'02 | Lip tint',2,'e88670')
    setting(1,'03 | Smile shadow',2,'a75441')
    setting(1,'Freckle seeds','Scale',146.)
    setting(1,'Small freckles',2,'78402b')
    for i in (5,6,20):
        dye(i,'Surface | roughness',.52,.677)
        setting(i,'Velvet scatter • pigment',0,.65)
        Graph(mat(i)).input('Sheen Weight',.031)
    setting(5,'Cocoa veins • pigment',0,.82)
    setting(5,'Hand drawn striations','Scale',530.)
    setting(5,'Natural batch variation',1,'241d1b')
    setting(5,'Natural batch variation',2,'372b26')
    setting(5,'Sculpting loop • striations','Strength',.41)
    for i in (10,11,18,19):
        pants=i in (11,19)
        dye(i,'Dye | shadow to washed',*(('4d667e','687f93') if pants else ('6f8ba6','93aabe')))
        setting(i,'Heather • pigment',0,.42)
        setting(i,'Soft yarn • pigment',0,.47)
        setting(i,'Bias variation • pigment',0,.49)
        setting(i,'Twill ribs','Strength',.186)
        setting(i,'Nap','Strength',.17)
        Graph(mat(i)).input('Sheen Weight',.083)
        if i in (18,19):
            setting(i,'Wheat topstitch',2,'ce9e66' if pants else 'e2b885')
            setting(i,'Stitch pitch • 6.55 mm',1,math.tau/.0059)
            node(i,'Stitch pitch • 6.55 mm').label='Stitch pitch • 5.9 mm'
    for i in (12,14,17):
        setting(i,'Warm marl • pigment',0,.29)
        setting(i,'Knit','Strength',.17)
    setting(15,'Canvas • pigment',0,.319)
    setting(16,'Chalk fill • pigment',0,.25)
    Graph(mat(15)).input('Base Color',node(15,'Canvas • pigment').outputs[0])
    setting(15,'Canvas • pigment',1,'fff2df')
    setting(16,'Chalk fill • pigment',1,'faecd9')
    Graph(mat(13)).input('Metallic',.56)
    Graph(mat(7)).input('Specular IOR Level',.355)
    Graph(mat(8)).input('Roughness',.147)
    Graph(mat(8)).input('Base Color','121416')
    collar()

def collar():
    # Topstitch pattern follows the free edge on the original collar control grid.
    o=bpy.data.objects['Collar | folded leaves']
    p=pts(o).reshape(22,9,3)
    a=np.zeros((22,9)); b=a.copy()
    a[:-1]=np.linalg.norm(np.diff(p,axis=0),axis=2)
    b[:,:-1]=np.linalg.norm(np.diff(p,axis=1),axis=2)
    a=np.cumsum(a[::-1],axis=0)[::-1]
    b=np.cumsum(b[:,::-1],axis=1)[:,::-1]
    attr(o,'Collar chart',np.column_stack([a.ravel(),b.ravel(),np.zeros(198)]))
    m=mat(10).copy();m.name='21 Denim • collar binding'
    o.data.materials[0]=m
    g=Graph(m)
    split=g.node('SeparateXYZ','Roll | cross')
    put(g.att('Collar chart','Vector'),split.inputs[0])
    u,v=split.outputs[:2]
    def dash(x,y):
        edge=g.op('ABSOLUTE',g.op('SUBTRACT',x,4.65))
        k=g.ramp('Inset 4.65 mm',edge,.51,1.12,(1.,0.))
        drift=g.op('SINE',g.op('MULTIPLY',y,1.085))
        return g.op('MULTIPLY',k,g.ramp('Pitch',g.op('ADD',drift,.64),.01,.48))
    alpha=g.op('MAXIMUM',dash(u,v),dash(v,u))
    g.input('Base Color',g.mix('Folded leaf | topstitch',alpha,g.b.inputs['Base Color'].links[0].from_socket,'e8bb81'))
    g.arrange()
def studio_environment():
    # Physical glossy rays see tall strip softboxes around the shooting bay.
    # Use angular coordinates in the World, never a painted reflection on the lens.
    nt=sc.world.node_tree
    nt.nodes.clear()
    def node(typ,x,y,label):
        n=nt.nodes.new('ShaderNode'+typ)
        n.label=label;n.location=(x,y);return n
    ray=node('LightPath',-180,720,'Ray paths')
    tc=node('TexCoord',-1470,160,'Environment direction')
    out=node('OutputWorld',1040,280,'Seamless studio')
    def bg(title,col,power,x,y):
        b=node('Background',x,y,title)
        put(col,b.inputs[0]);put(power,b.inputs[1])
        return b.outputs[0]
    total=None
    for i,deg in enumerate((-109,-52,-14,22,66,119)):
        y=100-i*250
        a=math.radians(deg)
        vec=node('VectorMath',-1250,y,'Panel %d • centre'%(i+1));vec.operation='SUBTRACT'
        put(tc.outputs['Generated'],vec.inputs[0])
        vec.inputs[1].default_value=(math.sin(a),-math.cos(a),.122 if i%2 else .09)
        k=node('VectorMath',-1040,y,'Softbox proportion');k.operation='MULTIPLY'
        put(vec.outputs[0],k.inputs[0]);k.inputs[1].default_value=(4.5,4.7,8.)
        l=node('VectorMath',-840,y,'Angular distance');l.operation='LENGTH'
        put(k.outputs[0],l.inputs[0])
        rng=node('MapRange',-635,y,'Feather glass')
        rng.inputs['From Min'].default_value=.48
        rng.inputs['From Max'].default_value=1.
        rng.inputs['To Min'].default_value=1.95 if i%2 else 1.15
        rng.inputs['To Max'].default_value=.08
        put(l.outputs['Value'],rng.inputs['Value'])
        if total is None:total=rng.outputs[0]
        else:
            mx=node('Math',-390,y,'Panel union');mx.operation='MAXIMUM'
            put(total,mx.inputs[0]);put(rng.outputs[0],mx.inputs[1]);total=mx.outputs[0]
    refl=bg('Satin • reflector bank','c3e5ff',total,-55,-315)
    amb=bg('Neutral bounce','ffffff',.25,6,170)
    paper=bg('Warm grey cyclorama','fffaf3',1.62,376,560)
    glossy=node('MixShader',342,178,'Incident light and reflected panels')
    put(ray.outputs['Is Glossy Ray'],glossy.inputs[0]);put(amb,glossy.inputs[1]);put(refl,glossy.inputs[2])
    show=node('MixShader',727,307,'Camera background')
    put(ray.outputs['Is Camera Ray'],show.inputs[0]);put(glossy.outputs[0],show.inputs[1]);put(paper,show.inputs[2])
    put(show.outputs[0],out.inputs[0])

if __name__=='__main__':
    assert sc['pass_lookdev']=='80'
    setup()
    edit()
    studio_environment()
    save('08_neutral_'+tag,True)
    preview('face head45 denim hair shoes fold front right back',h=846,d=565,s=7)
