"""New, authored greeting. All times are film frames, angles in degrees.
No test action or test frames are evaluated, copied or interpolated here.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_controls import pb,rig,reset,update,mode,archive,sc,tag,argv,out
from rig_base import *
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
digits=('Index','Middle','Ring','Little')
def r(axis,d):return Quaternion(axis,radians(d))
def q(x,y,z):return r(Z,z)@r(Y,y)@r(X,x)
def smile():return body().data.shape_keys.key_blocks['Smile | cheek + corner']
def curves(act):
    return [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
def rotations(n,poses,compose=q):
    b=pb('CTRL-'+n)
    base=b.bone.matrix_local.to_quaternion()
    last=None
    for f,*values in poses:
        value=base.inverted()@compose(*values)@base
        if last is not None and value.dot(last)<0:value.negate()
        b.rotation_quaternion=value
        b.keyframe_insert('rotation_quaternion',frame=f,group=b.name)
        last=value
def stage():
    def lens(name,f,center,span,tilt):
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data)
        bpy.data.collections['00 | Studio'].objects.link(ob)
        data.type='PERSP';data.lens=f;data.sensor_fit='VERTICAL';data.sensor_height=36.
        data.dof.use_dof=False;data.passepartout_alpha=1.
        a=radians(tilt)
        ob.location=Vector(center)+Vector((0,-math.cos(a),math.sin(a)))*(span*f/36)
        ob.rotation_euler=(Vector(center)-ob.location).to_track_quat('-Z','Y').to_euler()
        ob.hide_set(True)
        return ob
    full=lens('Greeting | Full',85,(-.032,-.008,.492),1.135,4.4)
    half=lens('Greeting | Half',78,(-.11,-.04,.67),.823,1.4)
    sc.camera=full
    sc.frame_start=1;sc.frame_end=120;sc.render.fps=24;sc.render.fps_base=1.
    sc.render.resolution_x=720;sc.render.resolution_y=900;sc.render.resolution_percentage=100
    sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
    sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
    sc.render.use_motion_blur=False
    sc.render.image_settings.compression=15
    for t,s in [(1,'Rest • listen'),(25,'See you'),(43,'Collect'),(60,'Palm opens'),(67,'Wave 1'),(81,'Wave 2'),(89,'Release'),(109,'Nod'),(120,'Settle')]:
        sc.timeline_markers.new(s,frame=t)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                st=area.spaces.active;st.camera=full;st.region_3d.view_perspective='CAMERA'
                st.region_3d.view_camera_zoom=13;st.overlay.show_overlays=False
def core():
    # Foot controls are fixed in Root space. Centre of gravity shifts toward
    # the support leg on screen right while the free shoulder opens.
    for s,h in SIDES:
        for n,k in [('Hand',0.),('Foot',1.)]:
            b=pb('IK-'+n+s);b['IK']=k
        b=pb('Pole-Knee'+s)
        b.location=b.bone.matrix_local.inverted()@v(84*h,486,698)
    b=pb('COG')
    for f,x,y,z in [(1,-19,2,-9),(15,-22,3,-7.5),(25,-21,3,-9),(33,-17,0,-7),
        (41,-9,-3,-10),(46,-10,-2,-14),(58,10,-6,-7),(65,14,-6,-6),
        (73,9,-6,-8),(81,13,-5,-6.5),(88,10,-5,-8),(96,-2,0,-10),(105,-14,1,-12),
        (110,-13,1,-9.5),(115,-11,0,-11),(120,-12,1,-9)]:
        b.location=b.bone.matrix_local.to_quaternion().inverted()@(Vector((x,y,z))*.001)
        b.keyframe_insert('location',frame=f,group=b.name)
    rotations('Pelvis',[(1,0,2.6,-3),(23,0,2.3,-3.6),(42,1,1.2,-1.8),(60,0,-1.6,1),(73,0,-1.1,0),(85,0,-1.7,1),(106,1,1.4,-1),(120,0,1.6,-1)])
    rotations('Spine',[(1,0,-1.3,-1),(22,-.4,-1.5,-.8),(41,1.1,-1.1,1),(48,.9,.4,-.5),(62,1,1.7,-.5),(73,1,.6,1),(81,1,1.3,-.6),(104,-.4,-1.5,.3),(114,1,-.9,.4),(120,.2,-.7,.1)])
    rotations('SpineUpper',[(1,0,-1.7,0),(16,-.8,-1.4,0),(29,.35,-1.2,-.6),(45,1,-.5,.6),
        (59,-.7,.6,1.4),(70,-.4,-1.4,.2),(81,-.9,.65,1.2),(93,.1,-.2,.1),(110,-.8,-1,1),(115,.4,-1,1),(120,.1,-1,1)])
    rotations('Chest',[(1,.9,-1.8,-3.3),(14,-.8,-1.4,-2.9),(26,.65,-1.9,-3.7),
        (34,.4,-.4,-1),(42,1.8,.7,1.4),(46,2,1.9,.1),(56,-.9,2.6,3),(62,-.6,2,2.8),
        (69,.4,.4,1),(76,-.5,2,3.2),(83,.4,.7,1.4),(91,.8,1.8,2),(103,1,-.9,-.5),
        (110,-.7,-1.1,.2),(115,.68,-1.15,-.4),(120,.3,-1.1,-.6)])
    rotations('Neck',[(1,.7,1,-6),(24,1,1.3,-6.8),(30,-1.7,0,-3),(38,-.5,-.7,1.5),
        (46,1.6,.6,.3),(60,-.9,1.5,-1.9),(71,.45,1,-1.2),(82,-.65,2,-1.6),(93,.3,.9,-.7),
        (108,.2,-1,1.1),(113,3.35,-.9,1.4),(119,-.6,-.2,1.3),(120,-.45,-.2,1.3)])
    rotations('Head',[(1,2.2,2.7,-13),(13,1.35,2.1,-14.5),(24,2.2,2.3,-15.8),
        (28,-1.7,2,-10),(34,-2.7,-1,3.4),(38,-1,-2,1.3),(43,1.15,-1,-.9),
        (49,-1.4,1.7,0),(60,-2,4.3,-1.1),(67,-1.45,3.15,-.5),(73,-.3,4.75,-1.2),
        (82,-2.05,3.6,-.4),(89,-.8,4.35,-1.1),(102,.6,.8,1.1),(109,-1.35,-.9,1),
        (114,4.6,-1.1,1),(119,-.55,-1,1.35),(120,-.4,-1,1.25)])
    for t,k in [(1,.075),(21,.038),(26,.05),(31,.17),(39,.54),(47,.63),(62,.89),(71,.8),
                (80,.96),(89,.9),(100,.72),(108,.68),(114,.5),(120,.31)]:
        smile().value=k;smile().keyframe_insert('value',frame=t,group='Expression')

def arms():
    # The quiet arm has its own pendulum and a delayed wrist, not a flipped wave.
    rotations('Clavicle.L',[(1,0,1.5,0),(16,0,.6,1),(30,0,1,0),(47,0,2.4,-2),(60,0,.6,-1),(85,0,1.3,.2),(107,0,2,0),(120,0,1,0)])
    rotations('UpperArm.L',[(1,-2,6,0),(20,-3,7,0),(34,-1,7,-1),(47,-4,6,0),
        (61,3,5,1),(73,1,5,0),(86,2,5.4,0),(105,-6,6.1,0),(112,-2,6,0),(120,-3,6.3,0)])
    rotations('Forearm.L',[(1,2,2,-3),(24,3,1,-1),(42,0,1,-3),(54,5,0,-1),
        (66,2,-1,-2),(83,3,0,-2),(99,1,0,-3),(110,0,1,-2),(120,3,0,-2)])
    rotations('Hand.L',[(1,2,-2,-1),(29,3,-3,1),(48,0,1,0),(66,-2,-5,2),(92,3,-2,0),(108,6,1,4),(120,2,-3,0)])
    rotations('Clavicle.R',[(1,0,1.2,0),(17,0,1.9,.6),(31,0,1,0),(41,0,1.5,1),
        (44,.4,-1,1.8),(51,-1,6.9,4.7),(58,0,10.4,5),(64,0,9.4,4),(70,0,10.8,5.5),
        (77,0,8.7,4.6),(84,0,10,5.1),(89,0,8.7,4.4),(99,0,.4,1),(105,0,-1,-.4),(111,0,1.5,0),(120,0,1,0)])
    rotations('UpperArm.R',[(1,1,-7.6,-1),(18,1.7,-8,-.5),(34,0,-7,0),(41,1.8,-6.7,-1),
        (45,3,-7.5,-1),(50,-4,4,1),(55,-9,26,2),(60,-9,42,1.5),
        (65,-8,39,2.5),(71,-10,43.5,1.8),(78,-9,39,2.3),(84,-10,42.5,1.8),(89,-8,40,2),
        (95,-14,19,1),(102,-7,-3,0),(108,1,-6.4,-.7),(113,-1,-5.3,0),(120,.35,-6.8,0)])
    long_arm=(pb('Forearm.R').bone.tail_local-pb('Forearm.R').bone.head_local).normalized()
    rotations('Forearm.R',[(1,3,-.4,2),(23,4,-1,3),(39,0,-1,6),(46,1,-1,4),
        (50,-8,12,10),(55,-10,57,23),(59,0,89,29),(62,4,98,33),
        (67,2,90,32),(73,4,103,34),(81,2,92,31),(87,4,101,35),(91,3,96,34),
        (96,-14,78,27),(102,-18,30,14),(109,2,1,4),(114,5,1.4,3),(120,2,-.25,3)],
        lambda a,b,t:r(Y,b)@r(X,a)@r(long_arm,t))
    # Wrist finishes two arcs after the elbow. Turn the palm out, not the knuckles.
    rotations('Hand.R',[(1,1,2,0),(30,-1,3,1),(45,3,3,2),(51,5,-8,-8),
        (56,2,0,-25),(61,-5,21,-39),(67,0,-1,-43),(73,-6,28,-39),
        (81,0,5,-43),(87,-5,23,-39),(92,-4,18,-36),(97,7,21,-27),
        (104,3,-5,-13),(109,-1,-7,2),(115,3,4,0),(120,0,2,1)],
        lambda a,b,t:r(Y,b)@r(X,a)@r(Z,t))
def fingers():
    for s,h in SIDES:
        for i,d in enumerate(digits+('Thumb',)):
            for j in range(3):
                lag=(0,1,2,3,1)[i]+(0,0,1)[j]
                def curl(a,spread):
                    if d=='Thumb':
                        return r(X,(.55*a-spread*1.28) if j==0 else .05*a)@r(Y,-h*a*(.32,.54,.31)[j])
                    return r(X,(i-1.5)*spread if j==0 else 0)@r(Y,h*a*(.78,.99,.68)[j]*(.84+i*.10))
                values=[(1,11,1),(24,12,1),(51,15,1),(65,10,1.2),(96,13,1),(120,11,1)]
                if s=='.R':
                    values=[(1,11,1),(33,12,1),(46+lag,16,.5),(52+lag,12,.9),(59+lag,1.1,6.5),
                            (68+lag,2.5,5.4),(74+lag,1.2,6.55),(82+lag,2.4,5.9),(88+lag,1.1,6.2),
                            (94+lag,3,4.4),(104+lag,14,.8),(111+lag,10,1.15),(120,11,1)]
                rotations(d+str(j+1)+s,values,curl)
def author():
    assert not bpy.data.actions and not sc.timeline_markers
    reset();stage();core();arms();fingers()
    for holder,suffix in [(rig(),''),(body().data.shape_keys,'_Smile')]:
        a=holder.animation_data.action;a.name='ACT_Greeting'+suffix
        for fc in curves(a):
            for k in fc.keyframe_points:
                k.interpolation='BEZIER'
                k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
            fc.update()
    sc['Greeting']='Film 24 | 120 frames | fixed 85 mm full, 78 mm half | legs IK, arms FK. No IK blend changes.'
    sc.frame_set(1);update()
def stepped():
    # Copy each independent action and sample the continuous f-curves at the
    # exposure frames, including all the quaternion components and facial keys.
    for holder,post in [(rig(),''),(body().data.shape_keys,'_Smile')]:
        a=holder.animation_data.action
        assert a.name=='ACT_Greeting'+post
        a.use_fake_user=True
        twin=a.copy();twin.name='ACT_Greeting_StopMotion'+post
        holder.animation_data.action=twin
        for fc in curves(twin):
            poses=[(f,fc.evaluate(f)) for f in range(1,121,2)]
            fc.keyframe_points.clear()
            for f,val in poses:fc.keyframe_points.insert(f,val,options={'FAST'}).interpolation='CONSTANT'
            fc.update()
    sc['Greeting']='On twos | 60 exposures at 24 fps. Every odd frame is held for one more frame.'
    sc.frame_set(1);update()
def keyviews():
    for f in [1,25,37,46,51,55,61,67,73,81,87,96,104,114,120]:
        sc.frame_set(f);shot('Greeting | Full',288,360,3,'v%03d'%f)
    for f in [61,67,81]:
        sc.frame_set(f);shot('Greeting | Half',400,500,4,'h%03d'%f)
def shot(cam,w,h,s,name):
    sc.camera=bpy.data.objects[cam]
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=s
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if 'twos' in argv:
        stepped();archive('twos_'+tag,True)
    else:
        assert Path(bpy.data.filepath).stem=='19_rig_refinement'
        author();archive('greeting_'+tag,True)
        if 'saveonly' not in argv:keyviews()
