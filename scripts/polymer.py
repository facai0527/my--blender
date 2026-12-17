"""08 • Editable Cycles clay, tailored twill, rubber and smoked acetate."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *

class Surface(Graph):
    def __init__(self,i):
        super().__init__(mat(i))
        self.i=i
        s=self.b.inputs['Base Color']
        self.base=s.links[0].from_socket if s.is_linked else s.default_value[:]
        tex=self.node('TexCoord','Metric • character root')
        tex.object=bpy.data.objects['ME | 1 m • sole origin']
        self.p=tex.outputs['Object']
        self.norm=None
    def noise(self,title,scale,detail=2.,coord=None,dist=0,rough=.57):
        a=self.node('TexNoise',title)
        a.noise_dimensions='3D'
        for key,val in [('Scale',scale),('Detail',detail),('Distortion',dist),('Roughness',rough)]:
            a.inputs[key].default_value=val
        put(coord if coord is not None else self.p,a.inputs['Vector'])
        return a.outputs['Fac']
    def vec(self,op,x,y,title):
        a=self.node('VectorMath',title)
        a.operation=op;put(x,a.inputs[0]);put(y,a.inputs[1])
        return a.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def bump(self,title,h,dist,strength):
        a=self.node('Bump',title)
        a.inputs['Distance'].default_value=dist
        a.inputs['Strength'].default_value=strength
        put(h,a.inputs['Height'])
        if self.norm is not None:put(self.norm,a.inputs['Normal'])
        self.norm=a.outputs[0]
    def color(self,k,hi,title):
        self.base=self.mix(title,k,self.base,hi)
    def tint(self,k,strength,title):
        self.base=self.mix(title,strength,self.base,k,'MULTIPLY')
    def texture(self,title,x,lo,hi,amount):
        self.tint(self.ramp(title,x,.28,.72,(lo,hi)),amount,title+' • pigment')
    def rough(self,x,lo,hi):
        self.input('Roughness',self.ramp('Surface | roughness',x,.26,.74,(lo,hi)))
    def sss(self,weight,radius):
        self.b.subsurface_method='RANDOM_WALK'
        self.input('Subsurface Weight',weight)
        self.input('Subsurface Scale',radius)
        self.input('Subsurface Radius',(1.,.54,.31))
    def finish(self):
        self.input('Base Color',self.base)
        if self.norm is not None:self.input('Normal',self.norm)
        for n in list(self.nodes):
            if n.type!='OUTPUT_MATERIAL' and not any(s.is_linked for s in n.outputs):
                self.nodes.remove(n)
        self.arrange()

def complexion(g):
    i=g.i
    g.sss(.135 if i==1 else .18,.00215 if i==1 else .003)
    g.input('Specular IOR Level',.26)
    body=g.noise('01 • kneaded pigment',56,3,dist=.17)
    grain=g.noise('02 • clay grain / 0.9 mm',1080,1.8,rough=.61)
    g.texture('Warmth',body,'f5ddd1','fff9f3',.27)
    g.texture('Micro pigment',grain,.71,1.22,.49)
    g.rough(g.noise('Uneven burnish',185,3),.52,.71)
    # Local half-whorls under diffuse burnish. Physical relief stays below 25 microns.
    shifted=g.vec('ADD',g.p,(-.027,.049,-.829),'Thumb centre')
    oval=g.vec('MULTIPLY',shifted,(.92,1.,1.46),'Oval print')
    wave=g.node('TexWave','03 • faint finger whorl')
    wave.wave_type='RINGS';wave.rings_direction='Y'
    put(oval,wave.inputs['Vector'])
    for n,val in [('Scale',485.),('Distortion',3.3),('Detail Scale',.105),('Detail',2.)]:wave.inputs[n].default_value=val
    island=g.ramp('Only in touched spots',g.noise('Touch mask',44,1),.49,.75)
    fp=g.op('MULTIPLY',island,wave.outputs['Fac'])
    g.bump('Finger impression',fp,.000085,.16)
    g.bump('Soft grain',grain,.00037,.21)
    if i==1:
        # A few small freckles confined to the nose and upper cheeks.
        a=g.node('TexVoronoi','Freckle seeds')
        a.voronoi_dimensions='3D'
        a.inputs['Scale'].default_value=172
        put(g.p,a.inputs['Vector'])
        speck=g.ramp('Soft flecks',a.outputs['Distance'],.045,.152,(1.,0.))
        spots=g.op('MULTIPLY',speck,g.att('Blush'))
        g.color(g.op('MULTIPLY',spots,.82),'91452d','Small freckles')
    else:
        g.color(g.ramp('Ear tint depth',body,.36,.7,(.03,.36)),'eb7358','Warm translucent concha')

def locks(g):
    broad=g.noise('Pigment | kneaded umber',160,3)
    grit=g.noise('Stipple',855,2)
    if g.i==5:
        guide=g.att('Curl coordinates','Vector')
        groove=g.vec('MULTIPLY',guide,(1.,1.,.15),'Along the lock')
        runs=g.noise('Hand drawn striations',445,2.2,groove,.27)
        g.texture('Cocoa veins',runs,.52,1.62,.67)
        g.bump('Sculpting loop • striations',runs,.00116,.34)
    g.texture('Clay marbling',broad,.67,1.36,.55)
    g.texture('Velvet scatter',grit,.43,1.54,.51)
    g.rough(broad,.56,.76)
    g.bump('Dry speckle',grit,.00037,.26)
    g.input('Specular IOR Level',.245)
    g.input('Sheen Weight',.042)
    g.input('Sheen Roughness',.68)

def optics(g):
    i=g.i
    g.input('IOR',1.51)
    if i==8:
        g.base='171719'
        g.input('Roughness',.116)
        g.input('Specular IOR Level',.46)
        g.input('Coat Weight',.19)
        g.input('Coat Roughness',.082)
    elif i==7:
        polish=g.noise('Acetate • hand buffed',235,2)
        g.rough(polish,.265,.385)
        g.input('Coat Weight',.16)
        g.input('Coat Roughness',.27)
        g.bump('Polished surface',polish,.00012,.06)
    else:
        nick=g.noise('Brushed pewter',729,1.7)
        g.rough(nick,.23 if i==9 else .35,.42 if i==9 else .55)
        g.bump('Satin',nick,.000125,.15)

def twill(g):
    trouser=g.i in (11,19)
    stitch=g.i in (18,19)
    wash=g.noise('01 • stonewash / 26 mm',38.,4.,dist=.12,rough=.61)
    mottled=g.noise('02 • yarn fade / 5 mm',200.,2.5)
    fiber=g.noise('03 • tuft / 1 mm',982.,1.8,rough=.64)
    # Bias runs across the three axes in metric space, rather than stretching UVs at the shoulders.
    bias=g.vec('DOT_PRODUCT',g.p,(2870.,2160.,-2410.),'Twill • bias')
    cross=g.vec('DOT_PRODUCT',g.p,(4190.,-3320.,3100.),'Twill • weft')
    jitter=g.op('MULTIPLY',mottled,4.7,'Uneven yarn')
    rib=g.op('SINE',g.op('ADD',bias,jitter))
    weft=g.op('SINE',g.op('ADD',cross,jitter))
    weave=g.op('ADD',g.op('MULTIPLY',rib,.31),g.op('MULTIPLY',weft,.14))
    weave=g.op('ADD',weave,fiber,'3/1 twill and nap')
    g.base=g.ramp('Dye | shadow to washed',wash,.235,.77,('405c76','7996ae') if trouser else ('597f9f','a8c1d1'))
    g.texture('Heather',mottled,.62,1.44,.54)
    g.texture('Soft yarn',fiber,.46,1.64,.54)
    g.texture('Bias variation',weave,.75,1.28,.55)
    if not stitch:
        mask=g.att('Wash map')
        g.color(g.op('MULTIPLY',mask,.21 if trouser else .18),'cddbe1','Worn edges & knees')
    g.rough(mottled,.73,.94)
    g.input('Specular IOR Level',.24)
    g.input('Sheen Weight',.115)
    g.input('Sheen Roughness',.72)
    g.bump('Twill ribs',weave,.000255,.22)
    g.bump('Nap',fiber,.00028,.2)
    if stitch:
        ds=g.op('MULTIPLY',g.att('Seam length'),math.tau/.00655,'Stitch pitch • 6.55 mm')
        k=g.ramp('Broken running stitch',g.op('SINE',ds),.01,.22,(0,1))
        # Map the sine wave from signed to unsigned before the ramp.
        sine=k.node.inputs[0].links[0].from_socket
        put(g.op('ADD',g.op('MULTIPLY',sine,.5),.5),k.node.inputs[0])
        k.node.color_ramp.elements[0].position=.166
        k.node.color_ramp.elements[1].position=.338
        k=g.op('MULTIPLY',k,g.att('Thread gauge'))
        g.color(k,'dbac72' if trouser else 'f1bf80','Wheat topstitch')
        g.bump('Thread lift',k,.00055,.42)

def miscellaneous(g):
    i=g.i
    speck=g.noise('Fibre | pigment',820 if i!=16 else 560,2)
    if i==14 or i==17 or i==12:
        jersey=g.vec('MULTIPLY',g.p,(1.,1.,.38),'Cotton direction')
        cotton=g.noise('Carded cotton',610,2,jersey)
        g.texture('Warm marl',cotton,.82,1.15,.53)
        g.rough(speck,.72,.9)
        g.input('Sheen Weight',.12)
        g.bump('Knit',cotton,.00041,.23)
    elif i==16:
        g.base='eedfcf'
        g.rough(speck,.64,.82)
        g.texture('Chalk fill',speck,.87,1.12,.4)
    elif i==15:
        g.base='f5e5d4'
        g.rough(speck,.53,.72)
        g.texture('Canvas',speck,.76,1.16,.56)
    else:
        g.rough(speck,.38,.57)
    g.bump('Grain',speck,.000275,.176 if i!=16 else .102)

def prepare():
    # A dark sideburn crossing the left helix was only apparent after assigning the hair pigment.
    for name in ['Layer 02 | curl 12','Temple | L 00']:
        o=bpy.data.objects[name]
        p=pts(o)
        d=np.zeros_like(p)
        if name.startswith('Layer'):
            d[:,1]=22*smooth((p[:,2]-132)/24)
            d[:,0]=7*smooth((p[:,2]-134)/19)
        else:
            d[:,0]=3.4*smooth((p[:,2]-137)/24)
            d[:,2]=-4.6*smooth((p[:,2]-158)/22)
        delta_key(o,'06c | Clear the helix',d)
    for i in range(1,21):
        g=Surface(i)
        fn=complexion if i in (1,2) else locks if i in (5,6,20) else optics if i in (7,8,9,13) else twill if i in (10,11,18,19) else miscellaneous
        fn(g);g.finish()

if __name__=='__main__':
    assert sc['pass_lookdev']=='70'
    setup()
    prepare()
    save('08_neutral_'+tag,True)
    preview('face denim hair head45 shoes front fold back right',h=856,d=570,s=6)
