"""Shared read-only source access, pixel-space coordinates and fixed Cycles test cameras."""
import bpy,numpy as np,sys,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tag=argv[0]
out=root/'renders'/tag
out.mkdir(exist_ok=True)
def save(name,history=False):
    path=root/('versions' if history else 'models')/(name+'.blend')
    if path.exists():raise FileExistsError(path)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    sc['pass_lookdev']=tag
    sc.render.filepath='//../renders/'+tag+'/front.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)

def pts(o):
    a=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',a)
    return (a.reshape(-1,3)+np.array(o.matrix_world.translation))*[980,980,-980]+[0,766,1003]
def G(x):return np.exp(-x*x)
def smooth(x):
    v=np.clip(x,0,1)
    return v*v*(3-2*v)
def attr(o,name,data):
    a=np.asarray(data)
    isvec=a.ndim==2
    at=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT_VECTOR' if isvec else 'FLOAT','POINT')
    at.data.foreach_set('vector' if isvec else 'value',np.ascontiguousarray(a,dtype=np.float32).ravel())
    o.data.update()
def delta_key(o,name,delta):
    if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
    k=o.shape_key_add(name=name,from_mix=False)
    xyz=pts(o)+delta
    loc=(xyz-[0,766,1003])/[980,980,-980]-np.array(o.matrix_world.translation)
    k.data.foreach_set('co',np.ascontiguousarray(loc,np.float32).ravel())
    k.value=1
    o.data.update()
def camera(name,deg,x,y,t,span,tilt=0):
    if bpy.data.objects.get('Test | '+name):return
    data=bpy.data.cameras.new('Test | '+name)
    cam=bpy.data.objects.new(data.name,data)
    bpy.data.collections['00 | Studio'].objects.link(cam)
    data.type='ORTHO'
    data.ortho_scale=span/980
    target=Vector((x,y-766,1003-t))/980
    a=math.radians(deg)
    b=math.radians(tilt)
    cam.location=target+2*Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.hide_set(True)
def setup():
    camera('head45',45,0,772,150,277)
    camera('hair',-25,0,775,105,234,19)
    camera('denim',18,12,759,377,309,4)
    camera('shoes',39,38,738,935,223,12)
    camera('mouth',13,0,705,200,132)
    camera('fold',-14,4,759,747,427)
    camera('knuckles',48,184,746,556,242)
    camera('bust',-6,0,761,196,383)
    sc.render.engine='CYCLES'
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=2
    sc.cycles.use_denoising=True
    sc.cycles.samples=6
    sc.render.use_persistent_data=True
    sc.render.resolution_percentage=100
    sc.camera=bpy.data.objects['Check | front']
    sc.render.resolution_x=520
    sc.render.resolution_y=1040
def preview(views,h=800,d=480,s=5):
    for name in views.split():
        sc.camera=bpy.data.objects.get('Check | '+name) or bpy.data.objects['Test | '+name]
        wide=name in ['front','right','back','left45','right45','display']
        sc.render.resolution_x=h//2 if wide else d
        sc.render.resolution_y=h if wide else d
        sc.cycles.samples=s if wide else s+2
        sc.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
