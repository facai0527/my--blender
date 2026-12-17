"""08 neutral, second correction: lens angles, mineral pigments & subtle relief tints."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tune_clay import *
assert sc['pass_lookdev']=='81'
setup()
for o in sc.objects:
    if o.type!='MESH':continue
    if o.name.startswith('Anatomy'):
        x,y,t=pts(o).T
        nostril=G((x-9.3)/3.8)*G((t-187.55+.25*(x-9.3))/1.64)*smooth((730-y)/24)
        attr(o,'Alar warmth',nostril*.56)
    if o.name.startswith('Ear | helix'):
        x,y,t=pts(o).T
        inside=.47*G((t-179)/14)*G((x-67)/11)
        attr(o,'Ear flush',inside)
for i in (1,2):
    setting(i,'Micro pigment • pigment',0,.382)
    setting(i,'Soft grain','Strength',.178)
    g=Surface(i)
    g.color(g.att('Alar warmth' if i==1 else 'Ear flush'),'813722' if i==1 else 'e75f45','Recess | local glaze')
    g.finish()
setting(1,'03 | Smile shadow',2,'a55640')
setting(5,'Sculpting loop • striations','Distance',.00129)
setting(5,'Cocoa veins • pigment',0,.88)
setting(5,'Velvet scatter • pigment',0,.72)
setting(5,'Dry speckle','Strength',.3)
Graph(mat(8)).input('Roughness',.104)
Graph(mat(8)).input('Base Color','181a1c')
Graph(mat(8)).input('Specular IOR Level',.52)
for n in sc.world.node_tree.nodes:
    if 'centre' in n.label:
        v=n.inputs[1].default_value
        v[2]=v[2]-.163
    if n.label=='Softbox proportion':
        n.inputs[1].default_value=(5.25,5.35,6.2)
    if n.label=='Feather glass':
        n.inputs['To Min'].default_value*=1.89
        n.inputs['To Max'].default_value=.135
        n.inputs['From Min'].default_value=.65
for i in (10,11,18,19):
    setting(i,'Soft yarn • pigment',0,.515)
    setting(i,'01 • stonewash / 26 mm','Scale',48.)
    node(i,'01 • stonewash / 26 mm').label='01 • stonewash / 21 mm'
    if i in (11,19):
        dye(i,'Dye | shadow to washed','536b81','688297')
    else:
        dye(i,'Dye | shadow to washed','738fa6','8da6ba')
for n in bpy.data.materials['21 Denim • collar binding'].node_tree.nodes:
    if n.label=='Dye | shadow to washed':
        n.color_ramp.elements[0].color=rgb('738fa6')
        n.color_ramp.elements[1].color=rgb('8da6ba')
    if n.label=='01 • stonewash / 26 mm':
        n.inputs['Scale'].default_value=48.
        n.label='01 • stonewash / 21 mm'
    if n.label=='Soft yarn • pigment':n.inputs[0].default_value=.515
save('08_clay_material')
preview('face head45 denim hair front right back fold shoes',h=800,d=548,s=7)
