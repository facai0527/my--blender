"""Measured A pose. Local +X is the character's left; SI units throughout Blender."""
from lookdev import *
from mathutils import Matrix,Quaternion
from math import radians,pi
CHAR='ME | 1 m • sole origin'
RIG='ME | Clay • motion'
SIDES=[('.L',1),('.R',-1)]
digits=('Index','Middle','Ring','Little')
def v(x,y,t):return Vector((x,y-766,1003-t))/980
def parts():return [o for o in sc.objects if o.type=='MESH' and o.parent and not o.name.startswith('Widget')]
def rig():return bpy.data.objects[RIG]
def body():return next(o for o in sc.objects if o.name.startswith('Anatomy'))
def mode(m):
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    a=rig();a.hide_set(False);a.select_set(True);bpy.context.view_layer.objects.active=a
    if m!='OBJECT':bpy.ops.object.mode_set(mode=m)
def archive(name,history=False):
    path=root/('versions' if history else 'models')/(name+'.blend')
    assert not path.exists(),path
    sc.render.filepath='//../renders/'+tag+'/preview_'
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    sc['rig_check']=tag
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
def shot(cam,w,h,s,name):
    sc.camera=bpy.data.objects.get('Check | '+cam) or bpy.data.objects['Test | '+cam]
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=s;sc.cycles.use_denoising=True;sc.render.use_persistent_data=True
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def make_skeleton():
    data=bpy.data.armatures.new('Clay | Skeleton')
    a=bpy.data.objects.new(RIG,data)
    grp=bpy.data.collections.new('05 | RIG • pose controls')
    sc.collection.children.link(grp);grp.objects.link(a)
    a.parent=bpy.data.objects[CHAR]
    a.show_in_front=True;data.display_type='OCTAHEDRAL'
    mode('EDIT')
    def bone(name,p,q,parent=None):
        b=data.edit_bones.new(name);b.head=p;b.tail=q;b.use_deform=name!='Root'
        if parent:
            b.parent=data.edit_bones[parent]
            b.use_connect=(b.head-b.parent.tail).length<.000001
        return b
    bone('Root',v(0,766,1003),v(0,666,1003))
    name='Root';p=v(0,765,583)
    for key,y,t in [('Pelvis',763,518),('Spine',763,450),('SpineUpper',767,386),('Chest',776,288),('Neck',775,231),('Head',770,55)]:
        q=v(0,y,t);bone(key,p,q,name);name=key;p=q
    for s,h in SIDES:
        def P(x,y,t):return v(h*x,y,t)
        p=P(16,774,305);parent='Chest'
        for key,pt in [('Clavicle',(102,779,323)),('UpperArm',(141,785,437)),('Forearm',(187,751,554)),('Hand',(205,743,600))]:
            q=P(*pt);bone(key+s,p,q,parent);p=q;parent=key+s
        def chain(label,pts):
            last='Hand'+s
            for i,(a1,b1) in enumerate(zip(pts,pts[1:])):
                key=label+str(i+1)+s
                bone(key,P(*a1),P(*b1),last);last=key
        chain('Thumb',[(191,727,578),(182,713,593),(178,706,609),(178,705,624)])
        for i,lab in enumerate(digits):
            y=719+i*15.4;t=603 if i in (0,3) else 606
            e=[652,658,656,648][i]
            chain(lab,[(x-i*.7,y+(i-1.5)*f*.8,t+(e-t)*f) for x,f in [(207,0),(207,.44),(202,.76),(198,1)]])
        p=P(44,765,583);parent='Pelvis'
        for key,pt in [('Thigh',(58,757,757)),('Shin',(66,775,932)),('Foot',(77,702,978)),('Toe',(84,658,981))]:
            q=P(*pt);bone(key+s,p,q,parent);p=q;parent=key+s
    mode('OBJECT')
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                st=ar.spaces.active
                st.region_3d.view_perspective='ORTHO'
                st.region_3d.view_rotation=Quaternion((1,0,0),pi/2)
                st.region_3d.view_distance=1.45;st.region_3d.view_location=(0,0,.5)
                st.overlay.show_overlays=True;st.overlay.show_floor=False
                st.overlay.show_axis_x=False;st.overlay.show_axis_y=False
                st.overlay.show_relationship_lines=False;st.shading.color_type='MATERIAL'
    sc.camera=bpy.data.objects['Check | front']
    sc.render.resolution_x=480;sc.render.resolution_y=960
    data.pose_position='POSE'
    print('Rest bones',len(data.bones))
def overlays():
    # Separate transient projection of true head/tail positions. Never saved.
    from palette import rgb
    mats=[]
    for col in ('14243a','ffe073','43fff1','ff7651'):
        m=bpy.data.materials.new('X-ray');m.use_nodes=True
        nt=m.node_tree;em=nt.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=rgb(col);em.inputs[1].default_value=2
        nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
        mats.append(m)
    for cam in ('front','right','right45'):
        ob=bpy.data.objects['Check | '+cam]
        M=ob.matrix_world
        verts=[];faces=[];ids=[]
        def poly(row,id,d):
            l=len(verts)
            verts.extend(M@Vector((x,y,-d)) for x,y in row)
            faces.append(tuple(range(l,len(verts))));ids.append(id)
        last=None
        for i,b in enumerate(rig().data.bones):
            if b.name=='Root':continue
            a,t=[(M.inverted()@p).to_2d() for p in (b.head_local,b.tail_local)]
            f=(t-a).normalized();n=Vector((-f.y,f.x))
            w=max(.0016,min(.007,b.length*.078))
            for k in (0,1):
                d=1.1-i*.00065-k*.00027
                mat=(2 if b.name.endswith('.L') else 3 if b.name.endswith('.R') else 1)*k
                r=w+(.00145 if not k else 0)
                p=a.lerp(t,.22)
                if (t-a).length>.001:
                    poly([a,p+n*r,t,p-n*r],mat,d)
                for u in (a,t):
                    poly([u+r*.70*Vector((math.cos(j*pi/9),math.sin(j*pi/9))) for j in range(18)],mat,d-.00006)
        me=bpy.data.meshes.new('Proof');me.from_pydata(verts,[],faces)
        for m in mats:me.materials.append(m)
        for p,j in zip(me.polygons,ids):p.material_index=j
        o=bpy.data.objects.new('Proof',me);sc.collection.objects.link(o)
        o.visible_glossy=False;o.visible_diffuse=False;o.visible_shadow=False
        shot(cam,486,972,4,cam)
        bpy.data.objects.remove(o,do_unlink=True)
