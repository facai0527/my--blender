"""Independent FK and two-link no-stretch IK chains with animator-facing custom shapes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
limbs=[('UpperArm','Forearm','Hand','Clavicle','Elbow'),('Thigh','Shin','Foot','Pelvis','Knee')]
def fk(b):return 'CTRL-'+b
def pole(p):return 'Pole-'+p
def target(p):return 'IK-'+p
def pb(n):return rig().pose.bones[n]
def update():bpy.context.view_layer.update()
def init():
    a=rig();data=a.data
    deform=[b.name for b in data.bones if b.use_deform]
    mode('EDIT')
    eb=data.edit_bones
    def make(n,parent,copy=None,p=None,q=None):
        b=eb.new(n);b.use_deform=False
        if copy:
            src=eb[copy];b.head=src.head;b.tail=src.tail;b.roll=src.roll
        else:b.head=p;b.tail=q
        b.parent=eb[parent];return b
    make('COG','Root',p=v(0,765,563),q=v(0,765,512))
    for n in deform:
        p=eb[n].parent.name
        parent='COG' if n=='Pelvis' else (p if p.startswith(('Hand','Foot')) else fk(p))
        make(fk(n),parent,n)
    for s,h in SIDES:
        for u,l,e,base,pol in limbs:
            p,j,t=[eb[b+s].head.copy() for b in (u,l,e)]
            ray=(t-p).normalized()
            point=j+((j-p)-ray*(j-p).dot(ray)).normalized()*.144
            make(pole(pol+s),'Root',p=point,q=point+Vector((0,0,.032)))
            make(target(e+s),'Root',e+s)
            make('M-'+u+s,fk(base+s if base=='Clavicle' else base),u+s)
            b=make('M-'+l+s,'M-'+u+s,l+s);b.use_connect=True
            b=make('M-'+e+s,'M-'+l+s,e+s);b.use_connect=True
    mode('POSE')
    for b in a.pose.bones:b.rotation_mode='QUATERNION'
    def follow(dst,src,k=None,rot=False):
        c=pb(dst).constraints.new('COPY_ROTATION' if rot else 'COPY_TRANSFORMS')
        c.name='Match • '+src;c.target=a;c.subtarget=src
        c.target_space='POSE';c.owner_space='POSE'
        if k:
            dr=c.driver_add('influence').driver;dr.type='AVERAGE'
            var=dr.variables.new();var.name='ik';var.type='SINGLE_PROP'
            var.targets[0].id=a;var.targets[0].data_path=pb(k).path_from_id()+'["IK"]'
        return c
    for n in deform:follow(n,fk(n))
    for s,h in SIDES:
        for u,l,e,base,pol in limbs:
            key=target(e+s);w=pb(key)
            w['IK']=0.
            w.id_properties_ui('IK').update(min=0.,max=1.,default=0.,description='0 FK | 1 IK. Match FK and target before switching')
            b=pb('M-'+l+s)
            c=b.constraints.new('IK');c.name='Two-link • '+pol
            c.target=a;c.subtarget=key;c.chain_count=2
            c.pole_target=a;c.pole_subtarget=pole(pol+s);c.use_stretch=False;c.iterations=128
            follow('M-'+e+s,key,rot=True)
            # Align pole with the character's measured plane, including mirrored roll.
            update()
            p=pb('M-'+u+s).head.copy();ray=(w.head-p).normalized()
            vec=lambda q:((q-p)-ray*(q-p).dot(ray)).normalized()
            want=vec(data.bones[l+s].head_local)
            got=vec(b.head)
            angle=math.atan2(ray.dot(got.cross(want)),got.dot(want))
            def measure(theta):
                c.pole_angle=theta;update()
                return (b.head-data.bones[l+s].head_local).length
            trials=[(measure(v),v) for v in (angle,-angle,0,pi)]
            best=min(trials)[1];err=measure(best)
            print('Pole',key,math.degrees(best),'err mm',1000*err,'end',1000*(b.tail-w.head).length)
            for n in (u,l,e):follow(n+s,'M-'+n+s,key)
    update()
    a['control_manual']='Root > COG > CTRL-Pelvis. IK-Hand/Foot.L/.R > Bone custom property IK = 0 FK / 1 IK.'
    a['Face']='Anatomy mesh > Shape Keys > Smile | cheek + corner'
    widgets(deform)
    mode('OBJECT')
    a.show_in_front=True
    for b in a.pose.bones:b.select=False
    data.bones.active=data.bones['COG']
    pb('COG').select=True
    update()
def widgets(deform):
    a=rig();data=a.data
    coll=bpy.data.collections.new('06 | WGT • non-render')
    sc.collection.children.link(coll);coll.hide_render=True
    shapes={}
    def shape(kind):
        if kind in shapes:return shapes[kind]
        co=[];edges=[]
        def line(row):
            i=len(co);co.extend(row)
            edges.extend((i+j,i+(j+1)%len(row)) for j in range(len(row)))
        def ring(y,r=1,n=24):line([(r*math.cos(2*pi*j/n),y,r*math.sin(2*pi*j/n)) for j in range(n)])
        if kind=='axis':
            ring(0);ring(0,.94)
            for i in range(4):
                d=Vector((math.cos(i*pi/2),math.sin(i*pi/2),0))
                # Root points forward; its local XZ plane is the floor.
                f=Vector((d.x,0,d.y));n=Vector((-d.y,0,d.x))
                line([f-n*.1,f*1.13,f+n*.1])
        elif kind=='box':
            for k in (0,1):line([(x,k,z) for x,z in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            edges.extend((i,i+4) for i in range(4))
        elif kind=='diamond':
            for k in range(3):
                row=[]
                for i in range(4):
                    v=[0,0,0];v[k]=math.cos(i*pi/2);v[(k+1)%3]=math.sin(i*pi/2);row.append(v)
                line(row)
        elif kind=='link':
            ring(.27,1,12);ring(.72,.8,12)
            edges.extend((i,i+12) for i in (0,3,6,9))
        else:ring(.25)
        m=bpy.data.meshes.new('Widget | '+kind);m.from_pydata(co,edges,[])
        ob=bpy.data.objects.new(m.name,m);coll.objects.link(ob);ob.hide_render=True;ob.hide_set(True)
        shapes[kind]=ob;return ob
    groups={key:data.collections.new(key) for key in ('01 • Core','02 • FK','03 • IK & poles','04 • Digits','05 • DEF','06 • Solver')}
    for b in data.bones:
        w=pb(b.name);n=b.name
        if n in deform:idx=5
        elif n.startswith('M-'):idx=6
        elif n.startswith(('IK-','Pole-')):idx=3
        elif n.startswith(tuple('CTRL-'+d for d in digits+('Thumb',))):idx=4
        elif n.endswith(('.L','.R')):idx=2
        else:idx=1
        for col in list(b.collections):col.unassign(b)
        list(groups.values())[idx-1].assign(b)
        if idx>=5:continue
        col=(1.,.63,.11) if idx==1 else ((.12,.87,1.) if n.endswith('.L') else (1.,.27,.16))
        if idx==3:col=(.22,1.,.43) if n.endswith('.L') else (1.,.24,.61)
        b.color.palette='CUSTOM';b.color.custom.normal=col
        b.color.custom.select=(1,.83,.28);b.color.custom.active=(1,1,.94)
        typ='ring';sz=.06;length=b.length
        if n=='Root':typ='axis';sz=.272
        elif n=='COG':typ='box';sz=.127;length=.018
        elif idx==1:sz={'CTRL-Head':.115,'CTRL-Pelvis':.105,'CTRL-Chest':.134,'CTRL-Spine':.094,'CTRL-SpineUpper':.102,'CTRL-Neck':.041}[n]
        elif idx==2:typ='link';sz=.044 if 'Arm' in n or 'Forearm' in n else .056
        if n.startswith(('CTRL-Clavicle','CTRL-Toe','CTRL-Hand','CTRL-Foot')):sz=.031
        if idx==4:typ='link';sz=.0091
        if n.startswith('IK-'):typ='box';sz=.036 if 'Hand' in n else .048
        if n.startswith('Pole-'):typ='diamond';sz=.026;length=sz
        w.custom_shape=shape(typ);w.use_custom_shape_bone_size=False
        w.custom_shape_scale_xyz=(sz,length,sz)
        if n=='CTRL-Head':w.custom_shape_translation=(0,.031,0)
        w.lock_scale=(n!='Root',)*3
        w.lock_location=(idx in (2,4) or (idx==1 and n not in ('Root','COG','CTRL-Pelvis')),)*3
        if n.startswith('Pole-'):w.lock_rotation=(True,)*3
    for g in list(groups.values())[-2:]:g.is_visible=False
    data.show_names=False
def reset():
    for p in rig().pose.bones:
        p.matrix_basis=Matrix.Identity(4)
        if 'IK' in p:p['IK']=0.
    rig().update_tag();update()
if __name__=='__main__':
    init();reset()
    from rig_skin import verify
    verify()
    for w in rig().pose.bones:
        if 'IK' in w:w['IK']=1.
    rig().update_tag();update()
    print('IK rest',[(n,round(math.degrees(pb(n).matrix.to_quaternion().rotation_difference(pb(n).bone.matrix_local.to_quaternion()).angle),2)) for n in ('UpperArm.L','Forearm.L','Hand.L','Thigh.L','Shin.L','Foot.L')])
    reset()
    archive('ctrl_'+tag,True)
