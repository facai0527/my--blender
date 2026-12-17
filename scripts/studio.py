"""09 • soft tungsten key, cool edge, subtle low return. Checks remain orthographic."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
assert sc['pass_lookdev']=='82'
test=tag=='90'
setup()
def panel(name,location,target,watts,diameter,color):
    obj=bpy.data.objects.get(name)
    if not obj:
        light=bpy.data.lights.new(name,'AREA')
        obj=bpy.data.objects.new(name,light)
        bpy.data.collections['00 | Studio'].objects.link(obj)
        obj.hide_set(True)
    obj.location=location
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.data.energy=watts
    obj.data.shape='DISK'
    obj.data.size=diameter
    obj.data.color=color

panel('Key | softbox',(.86,-1.22,1.56),(0,0,.68),63,1.24,(1.,.88,.78))
panel('Fill | bounce',(-.99,-1.13,1.05),(0,0,.59),26,1.18,(.79,.87,1.))
panel('Rim | softbox',(-.8,.48,1.38),(0,0,.74),33,.54,(.235,.50,1.))
panel('Return | low bounce',(.69,.88,.42),(0,0,.39),13,1.1,(1.,.95,.89))
if not test:
    panel('Key | softbox',(.82,-1.27,1.78),(0,0,.69),68,1.18,(1.,.896,.806))
    panel('Fill | bounce',(-.99,-1.13,1.12),(0,0,.64),24,1.23,(.80,.875,1.))
    panel('Rim | softbox',(-.82,.52,1.39),(0,0,.76),25,.55,(.32,.56,1.))
    panel('Return | low bounce',(.64,.97,.53),(0,0,.45),17,1.18,(1.,.937,.84))
    bpy.data.objects['Fill | bounce'].visible_glossy=False
    for n in sc.world.node_tree.nodes:
        if n.label=='Satin • reflector bank':n.inputs[0].default_value=rgb('acdafa')
        if n.label=='Feather glass':n.inputs['To Min'].default_value*=1.18
for n in sc.world.node_tree.nodes:
    if n.label=='Warm grey cyclorama':
        n.inputs[0].default_value=rgb('fffaf0')
        n.inputs[1].default_value=1.66
    if n.label=='Neutral bounce':n.inputs[1].default_value=.235

def stage():
    # A separate, unparented studio receiver, hidden from non-camera rays.
    # It only appears for the extra downward-looking display camera and shoe test.
    mesh=bpy.data.meshes.new('Studio | sweep')
    mesh.from_pydata([(-4,-4,-.00015),(4,-4,-.00015),(4,4,-.00015),(-4,4,-.00015)],[],[(0,1,2,3)])
    floor=bpy.data.objects.new('Studio | shadow floor',mesh)
    bpy.data.collections['00 | Studio'].objects.link(floor)
    floor.hide_set(True)
    floor.visible_diffuse=False;floor.visible_glossy=False
    floor.visible_shadow=False
    m=bpy.data.materials.new('Studio • shadow paper');m.use_nodes=True
    g=Graph(m)
    m.node_tree.nodes.remove(g.b)
    ao=g.node('AmbientOcclusion','Floor | contact only')
    ao.samples=4
    ao.inputs['Distance'].default_value=.116
    ao.inputs['Color'].default_value=rgb('fffaf0')
    ao.location=(-520,30)
    ink=g.node('Emission','Match neutral paper')
    ink.location=(-170,30)
    put(ao.outputs['Color'],ink.inputs['Color'])
    put(1.66,ink.inputs['Strength'])
    put(ink.outputs[0],g.nodes['Material Output'].inputs[0])
    if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    mesh.materials.append(m)
stage()
camera('display',-17,0,764,513,1080,5)
sc['Guide']='1 m / neutral clay: 08. Warm key + cool rim: 09. Full views 1:2; detail cameras 1:1. No compositing.'
sc.cycles.samples=8
sc['style']='Soft peach; espresso clay; washed twill. No external image textures.'
sc['review_cameras']='Check | front, right, back, right45 (1:2); Check | face, Test | head45, hair, denim, shoes (1:1).'
save('09_studio_'+tag if test else '09_material_preview',test)
if test:
    preview('bust face display front back right denim shoes hair',h=792,d=510,s=6)
else:
    preview('front right45 right back display left45',h=1040,s=8)
    preview('face head45 hair denim shoes fold bust knuckles profile',d=698,s=8)
