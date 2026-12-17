"""12 • hand-rubbed polymer clay and smoked glass, under the neutral review lights."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tune_clay import *
from art_forms import mixed,find
assert Path(bpy.data.filepath).stem=='11_artistic_face'
o=find('Anatomy')
x,y,t=mixed(o).T
f=smooth((750-y)/32)
def spot(a,b,w,h):return G((x-a)/w)*G((t-b)/h)*f
thin=.8*spot(0,182,18,13)+.54*spot(0,211,22,9)+.22*spot(38,191,18,18)
attr(o,'Wax | translucency',thin)
attr(o,'Touch | polished areas',np.clip(.91*spot(0,181,12,12)+.7*spot(0,210,22,8)+.5*spot(18,132,27,12),0,1))
attr(o,'Touch | arches',np.clip(spot(36,193,15,16)+spot(9,231,12,7)+spot(45,128,15,15),0,1))
for i in (1,2):
    g=Surface(i)
    g.norm=g.b.inputs['Normal'].links[0].from_socket
    def mul(k,l):return g.op('MULTIPLY',k,l)
    burnish=g.noise('Hand | pressure pads',73,1.25,dist=.29)
    pores=g.noise('Hand | mineral pigment • fine',1780,1.2,rough=.48)
    patch=g.ramp('Hand | mottled patches',burnish,.31,.7,(.21,.76))
    if i==1:
        g.sss(g.op('ADD',.136,mul(.245,g.att('Wax | translucency'))),.00335)
        polished=g.att('Touch | polished areas')
        k=mul(patch,g.op('SUBTRACT',1.,mul(.77,polished)))
        sheen=g.mix('Oil & powder',polished,node(i,'Surface | roughness').outputs[0],(.47,.47,.47,1))
        g.input('Roughness',sheen)
        fp=mul(g.att('Touch | arches'),g.ramp('Incomplete prints',burnish,.305,.63))
        whorl=node(i,'03 • faint finger whorl')
        whorl.inputs['Scale'].default_value=283
        whorl.inputs['Distortion'].default_value=1.9
        put(mul(fp,whorl.outputs['Fac']),node(i,'Finger impression').inputs['Height'])
        setting(i,'Finger impression','Distance',.000173)
        setting(i,'Finger impression','Strength',.31)
        setting(i,'01 | Cheek & tip warmth',1,'ffbb8a')
        setting(i,'01 | Cheek & tip warmth',2,'fa7754')
        setting(i,'02 | Lip tint',2,'e8856a')
        setting(i,'03 | Smile shadow',2,'994737')
    else:
        k=patch
        g.sss(.315,.00465)
        setting(2,'Warm translucent concha',2,'fc8360')
    dye(i,'Surface | roughness',.55,.715)
    setting(i,'Micro pigment • pigment',0,.227)
    setting(i,'Soft grain','Strength',.116)
    setting(i,'Warmth • pigment',0,.36)
    g.tint(g.ramp('Porcelain dust',pores,.29,.71,(.79,1.21)),k,'Fleck density')
    g.bump('Thumb roll | broad',burnish,.00098,.325)
    g.bump('Powder pressed into clay',pores,.00013,.18)
    put(mul(.18,k),node(i,'Powder pressed into clay').inputs['Strength'])
    g.input('Specular IOR Level',.253)
    g.finish()
for i in (5,6,20):
    g=Surface(i)
    g.norm=g.b.inputs['Normal'].links[0].from_socket
    if i==5:
        setting(i,'Natural batch variation',1,'251d19')
        setting(i,'Natural batch variation',2,'3c2d25')
        setting(i,'Along the lock',1,(1.,1.,.24))
        setting(i,'Hand drawn striations','Scale',408.)
        setting(i,'Sculpting loop • striations','Strength',.32)
        setting(i,'Cocoa veins • pigment',0,.64)
        coord=g.vec('MULTIPLY',g.att('Curl coordinates','Vector'),(1.,1.,.078),'Left by the rake')
        rake=g.noise('Thumb | interrupted rake',204,2.1,coord,.44)
        g.bump('Scored clay',g.ramp('Channels',rake,.32,.6),.00084,.24)
    if i==20:
        g.base=g.mix('Baked umber',.54,g.base,'30231d')
        g.bump('Brow knife',g.noise('Carved blocks',345,2.3,dist=.21),.0017,.46)
    dye(i,'Surface | roughness',.535,.73)
    g.input('Sheen Weight',.052)
    g.input('Specular IOR Level',.26)
    g.finish()
dye(7,'Surface | roughness',.37,.51)
g=Graph(mat(7))
g.input('Base Color','292322')
g.input('Specular IOR Level',.29)
g.input('Coat Weight',.062)
g.input('Coat Roughness',.37)
g=Graph(mat(8))
g.input('Roughness',.086)
g.input('Coat Weight',.13)
g.input('Specular IOR Level',.49)
g.input('Base Color','252221')
save('clay_'+tag,True)
preview('bust face head45 profile mouth hair',d=586,s=6)
