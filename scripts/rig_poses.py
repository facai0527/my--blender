"""Individual stepped test cards only; no interpolation or performance animation."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_controls import *
from rig_review import world
from rig_skin import REST
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def rot(axis,d):return Quaternion(axis,radians(d))
def orient(name,q):
    p=pb(name)
    rest=p.bone.matrix_local.to_quaternion()
    p.rotation_quaternion=rest.inverted()@q@rest
def place(name,pt):
    p=pb(name)
    p.location=p.bone.matrix_local.inverted()@Vector(pt)
def shift(x,y,z):
    place('COG',pb('COG').bone.head_local+Vector((x,y,z))*.001)
def limb(s,which,pt=None,goal=None,q=None):
    pol='Elbow' if which=='Hand' else 'Knee'
    n='IK-'+which+s
    pb(n)['IK']=1.
    if pt is not None:place(n,pt)
    if goal is not None:place('Pole-'+pol+s,goal)
    if q is not None:orient(n,q)
def curl(s,h,d,spread=0):
    for i,f in enumerate(digits):
        for j,k in enumerate((.75,1.,.69)):
            q=rot(Y,h*d*k*(.84+i*.085))
            if j==0:q=rot(X,(i-1.5)*spread)@q
            orient(fk(f+str(j+1)+s),q)
    orient(fk('Thumb1'+s),rot(X,.5*d-spread)@rot(Y,-h*.31*d))
    orient(fk('Thumb2'+s),rot(Y,-h*.55*d))
    orient(fk('Thumb3'+s),rot(Y,-h*.27*d))
def pose(i):
    reset()
    for s,h in SIDES:
        def setq(n,q):orient(fk(n+s),q)
        setq('UpperArm',rot(Y,h*9))
        setq('Forearm',rot(Y,h*(-1))@rot(X,5))
        curl(s,h,10)
        if i==2:
            parent=rot(Y,-h*9)
            setq('Clavicle',parent)
            for link in ('UpperArm','Forearm','Hand'):
                rest=pb(link+s).bone
                q=(rest.tail_local-rest.head_local).rotation_difference(X*h)
                setq(link,parent.inverted()@q)
                parent=q
            curl(s,h,2,2)
        if i==3:
            setq('UpperArm',rot(Y,h*6)@rot(X,-4))
            setq('Forearm',rot(Y,h*6)@rot(X,-68))
            curl(s,h,29)
        if i==4 and h==-1:
            setq('Clavicle',rot(Y,10))
            setq('UpperArm',rot(Y,42)@rot(X,12))
            setq('Forearm',rot(Y,92)@rot(X,-8))
            setq('Hand',rot(Y,17)@rot(Z,69))
            curl(s,h,1,7)
        if i==5:
            setq('UpperArm',Quaternion());setq('Forearm',Quaternion())
            limb(s,'Hand',v(115*h,729,483),v(310*h,818,421),rot(Y,h*30)@rot(X,-28))
            curl(s,h,9)
        if i==6:
            setq('UpperArm',rot(X,-27)@rot(Y,h*6))
            setq('Forearm',rot(X,-4))
        if i==7:
            limb(s,'Foot',goal=v(123*h,505,692))
            setq('UpperArm',rot(X,-78)@rot(Y,h*8))
            setq('Forearm',rot(X,-8)@rot(Y,h*12))
        if i==8:
            limb(s,'Foot',v(76,614,785) if h>0 else None,v(85*h,511,680),rot(X,-13 if h>0 else 0))
            setq('UpperArm',rot(X,-23*h)@rot(Y,-h*4))
            setq('Forearm',rot(X,18-12*h))
        if i==10:
            limb(s,'Foot',v(82,740,932) if h>0 else None,v(75*h,488,697))
            setq('UpperArm',rot(Y,h*(7+h))@rot(X,5*h))
            setq('Forearm',rot(X,6+7*h))
            curl(s,h,11+h*5)
    if i==4:orient('CTRL-Head',rot(Z,-10)@rot(Y,6))
    if i==6:
        orient('CTRL-Pelvis',rot(X,6));orient('CTRL-Spine',rot(X,12))
        orient('CTRL-SpineUpper',rot(X,10));orient('CTRL-Chest',rot(X,6));orient('CTRL-Head',rot(X,-9))
        shift(0,36,-6)
        for s,h in SIDES:limb(s,'Foot',goal=v(h*83,480,692))
    if i==7:
        shift(0,79,-107)
        orient('CTRL-Pelvis',rot(X,10));orient('CTRL-Spine',rot(X,10))
        orient('CTRL-Chest',rot(X,7));orient('CTRL-Neck',rot(X,-7));orient('CTRL-Head',rot(X,-12))
    if i==8:
        shift(-49,1,-7);orient('CTRL-Chest',rot(Y,-3)@rot(Z,7))
    if i in (9,11):
        d=1 if i==9 else -1
        orient('CTRL-Neck',rot(Z,14*d));orient('CTRL-Head',rot(Z,d*33))
    if i==10:
        shift(-23,1,-11);orient('CTRL-Pelvis',rot(Y,3))
        orient('CTRL-Chest',rot(Y,-6)@rot(Z,5));orient('CTRL-Head',rot(Z,-12)@rot(Y,7))
    rig().update_tag();update()
names=['Rest','01','02','03','04','05','06','07','08','09','10','09R']
labels=['A pose','stand','arms 90','elbows','wave','akimbo','lean','squat','balance','turn L','relax','turn R']
def shots():
    for i,(ang,t,span) in enumerate([(0,505,1090),(0,505,1090),(0,505,1240),(54,508,1090),(-9,501,1090),
            (0,504,1090),(73,549,1028),(49,564,969),(32,517,1090),(0,208,432),(-15,510,1090),(0,208,432)]):
        camera('Pose '+names[i],ang,0,((690 if i==6 else 748) if i not in (1,2,4,5) else 766),t,span,0 if i in (9,11) else 3.1)
def animate():
    a=rig();shots()
    sc.frame_start=0;sc.frame_end=11;sc.render.fps=24
    for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
    for i in range(12):
        if i==0:reset()
        else:pose(i)
        for b in a.pose.bones:
            if b.name.startswith(('CTRL-','IK-','Pole-')) or b.name in ('COG','Root'):
                if not all(b.lock_location):b.keyframe_insert('location',frame=i,group=b.name)
                if not all(b.lock_rotation):b.keyframe_insert('rotation_quaternion',frame=i,group=b.name)
                if 'IK' in b:b.keyframe_insert('["IK"]',frame=i,group=b.name)
        m=sc.timeline_markers.new(names[i]+' | '+labels[i],frame=i)
        m.camera=bpy.data.objects['Test | Pose '+names[i]]
    action=a.animation_data.action;action.name='CHECK ONLY | 10 poses + reverse • stepped'
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
    sc.render.resolution_x=448;sc.render.resolution_y=560;sc.cycles.samples=6
    sc.frame_set(1);update()
def one(i,high=False):
    sc.frame_set(i);update()
    n=names[i]
    if i==2:print('T pose joint z mm',[[round(pb(b+s).head.z*1000,3) for b in ('UpperArm','Forearm','Hand')] for s,h in SIDES],flush=True)
    print('POSE',n,[(b.name,round((b.head-pb(b.name[3:]).head).length*1000,2)) for b in rig().pose.bones if b.get('IK',0)>.9],flush=True)
    shot('Pose '+n,448 if high else 336,560 if high else 420,6 if high else 4,n)
def inserts():
    # In memory only. Bound timeline markers otherwise reclaim the camera at render time.
    for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
    for i,bone,az,span,label in [(2,'UpperArm.L',0,219,'shoulder'),(3,'Forearm.L',68,224,'elbow'),(4,'Middle1.R',-16,181,'wave'),(5,'Forearm.L',-8,245,'crease'),(7,'Shin.L',70,356,'knee'),(8,'Thigh.L',2,363,'waist')]:
        sc.frame_set(i);update()
        p=pb(bone).head*980
        camera('QC '+label,az,p.x,p.y+766,1003-p.z,span)
        shot('QC '+label,352,352,5,label)
    sc.frame_set(9);update()
    body().data.shape_keys.key_blocks['Smile | cheek + corner'].value=.8
    shot('Pose 09',360,450,6,'smile')
if __name__=='__main__':
    animate()
    archive('test_'+tag,True)
    for i in range(1,12):one(i)
