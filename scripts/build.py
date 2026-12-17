import bpy,sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import clay as c
from clay import S,V,xyz,pi,sin,cos,ROOT,spec
import body

args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
stage=int(tag[0])
dest=ROOT/('models' if 'save' in args else 'versions')/(spec['stages'][stage-1]+('' if 'save' in args else '_'+tag)+'.blend')
if dest.exists():raise FileExistsError(dest)
c.reset(int(tag[1]))
body.anatomy(stage>1)
if stage>1:
    import face
    face.details()
if stage>2:
    import hair
    hair.make()
if stage>3:
    import outfit
    outfit.make()
sc=c.scene
if stage==5 and c.rev>=3:
    import conform
    conform.apply()
c.group('00 | Studio')
def add(obj):
    ob=bpy.data.objects.new(obj.name,obj)
    c.col.objects.link(ob)
    ob.hide_set(True)
    return ob
def aim(ob,p,at):
    ob.location=V(p)
    ob.rotation_euler=(V(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def softbox(label,p,power,size):
    data=bpy.data.lights.new(label,'AREA')
    data.shape='DISK'
    data.energy=power
    data.size=size
    aim(add(data),p,(0,0,.62))
softbox('Key | softbox',(-.89,-1.32,1.75),64,.92)
softbox('Fill | bounce',(1.22,-.72,1.13),20,.93)
softbox('Rim | softbox',(.45,1,1.51),35,.84)
sc.world=bpy.data.worlds.new('Paper | neutral studio')
sc.world.use_nodes=True
nt=sc.world.node_tree
bg=nt.nodes.get('Background')
bg.inputs[0].default_value=(1,1,1,1)
mix=nt.nodes.new('ShaderNodeMath')
mix.operation='MULTIPLY_ADD'
mix.inputs[1].default_value=.62
mix.inputs[2].default_value=.13
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
nt.links.new(mix.outputs[0],bg.inputs[1])
sc.render.engine='CYCLES'
sc.cycles.samples=4 if stage<5 else 6
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='Standard'
sc.view_settings.exposure=-1.08
mix.inputs[1].default_value=1.48
mix.inputs[2].default_value=.21
out=ROOT/'renders'/tag
out.mkdir(exist_ok=True)
views=[]
for key,deg,close in [('front',0,0),('right',90,0),('back',180,0),('left45',-45,0),('right45',45,0),('face',0,1),('profile',90,1)]:
    a=deg*pi/180
    data=bpy.data.cameras.new('Check | '+key)
    data.type='ORTHO'
    data.ortho_scale=(292 if close else 1040)*S
    ob=add(data)
    target=xyz((0,777 if close else 766,153 if close else 513))
    aim(ob,target+V((sin(a),-cos(a),0))*2,target)
    views.append((ob,key,close))
sc.camera=views[0][0]
sc.render.resolution_percentage=100
def size(close):
    h=(620 if stage==5 else 372) if close else (1040 if stage==5 else 560)
    sc.render.resolution_x=h if close else round(h*.5)
    sc.render.resolution_y=h
size(0)
sc.render.filepath='//../renders/'+tag+'/front.png'
sc['work_pass']=tag
sc['scale_note']='980 px = 1 m | orthographic | normalized study'
sc['assembly']='00 studio | 01 body | 02 face | 03a/b hair | 03c shades | 04a-f clothing'
sc['preview']='Orthographic. Full 1:2, head details 1:1. Gray work light only.'
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_start=.001
            sp.region_3d.view_distance=1.6
            sp.region_3d.view_location=(0,0,.5)
            sp.region_3d.view_rotation=views[0][0].rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
            sp.overlay.show_overlays=False
            sp.shading.show_cavity=True
            sp.shading.cavity_type='BOTH'
            sp.shading.color_type='MATERIAL'
            sp.shading.background_type='VIEWPORT'
            sp.shading.background_color=(.18,.18,.18)
bpy.context.view_layer.update()
print('BUILD',tag,len(sc.objects),len(bpy.data.meshes),flush=True)
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
for cam,key,close in views:
    sc.camera=cam
    size(close)
    sc.render.filepath=str(out/(key+'.png'))
    bpy.ops.render.render(write_still=True)
