"""ME | non-destructive lip split, orbital fitting and interior sculpture."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
from art_forms import mixed,find,smile
from math import cos,sin,sqrt
import bmesh
S=np.array([980,980,-980])
O=np.array([0,766,1003])
N=26146
MID=18318
J=17
def mat(name,rgb,rough=.56,subs=.0):
    m=bpy.data.materials.new('22 | '+name)
    m.use_nodes=True;m.diffuse_color=(*rgb,1)
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=m.diffuse_color
    n.inputs['Roughness'].default_value=rough
    n.inputs['Specular IOR Level'].default_value=.23
    n.inputs['Subsurface Weight'].default_value=subs
    n.inputs['Subsurface Scale'].default_value=.0014
    return m
def stage():
    setup()
    for n,a,y,t,w in [('Face',0,755,170,320),('Three',45,751,166,315),('Side',90,752,166,315),('Lips',0,691,197,148),('Eyes',0,704,153,157),('Cutaway',22,710,210,97)]:
        camera('22 '+n,a,0,y,t,w)
    sc.camera=bpy.data.objects['Test | 22 Face']
    sc.render.resolution_x=384;sc.render.resolution_y=416
    sc.render.fps=24;sc.render.fps_base=1;sc.cycles.samples=4
    sc.cycles.use_animated_seed=False;sc.render.use_motion_blur=False
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=12
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active;sp.camera=sc.camera;sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=11;sp.overlay.show_overlays=False
def snap(n,cam='Face',w=320,h=346,s=4):
    sc.camera=bpy.data.objects['Test | 22 '+cam]
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=s
    sc.render.filepath=str(out/(n+'.png'))
    bpy.ops.render.render(write_still=True)
def shades(on):
    for ob in sc.objects:
        if ob.name.startswith('Shades |'):ob.hide_render=not on
def key(a,name,delta,val=0):
    delta_key(a,name,delta)
    block=a.data.shape_keys.key_blocks[name];block.value=val
    return block
def split():
    a=body();mesh=a.data;old=mesh.shape_keys
    assert len(mesh.vertices)==N and not old.animation_data
    mesh.use_fake_user=True
    oldpos=pts(a)
    assert abs(oldpos[MID,2]-210)<.01
    verts=list(oldpos);faces=[];indices=[]
    # Split exactly one edge row (34 edges after Mirror). All old vertex IDs survive.
    # New lower lip follows the old seam with a 0.16 drawing-unit clearance.
    copies=[*range(N)];scale=[1.]*N
    for i in range(J):
        copies.append(MID+i);scale.append(1.)
        r=oldpos[MID+i].copy();w=1-(i/J)**3
        r[2]+=.026*w;verts[MID+i]=r-[0,0,.052*w];verts.append(r)
    for f in mesh.polygons:
        vs=list(f.vertices)
        if max(vs)>=MID+129 and min(vs)>=MID:
            vs=[k-MID+N if MID<=k<MID+J else k for k in vs]
        faces.append(vs);indices.append(0)
    first=len(faces)
    prev=list(range(MID,MID+J+1))+list(reversed(range(N,N+J)))
    boundary=prev[:]
    # From vermilion return over the wet line into the oral vestibule,
    # vault, curved cheeks and back wall. Front rings share both commissures.
    for dep,width,ht,fall,m in [(.75,23.2,.28,1,0),(1.85,23.6,1.4,.98,1),
        (3.4,24.6,5.1,.93,1),(6.6,25.9,11,.81,1),(12,27.5,14,.57,1),
        (21,28,15,.38,1),(32,26,15,.22,1),(42,22,12,.14,1),(49,15,9,.06,1),(53,6,4,.02,1)]:
        nxt=[]
        for j,src in enumerate(boundary):
            i=min(j,2*J-j);u=i/J;v0=np.array(verts[src])
            w=min(1,dep/18);ang=j*pi/(2*J)
            q0=sqrt(max(0,1-u*u))
            dx=(1-w)*u+w*sin(ang)
            transverse=(1-w)*q0*(1 if j<J else -1)+w*cos(ang)
            center=(1-w)*210+w*211
            co=[width*dx, (1-w)*v0[1]+w*691+dep+1.8*w*dx**2,center-ht*transverse]
            nxt.append(len(verts));verts.append(co);copies.append(copies[src]);scale.append(fall)
        for i in range(2*J):
            faces.append([prev[i],prev[i+1],nxt[i+1],nxt[i]]);indices.append(m)
        prev=nxt
    end=len(verts);verts.append([0,746,211]);copies.append(MID);scale.append(0.)
    for i in range(2*J):
        faces.append([prev[i],prev[i+1],end]);indices.append(1)
    m=bpy.data.meshes.new('22 | Continuous lip • cheeks • palate')
    loc=np.array(a.matrix_world.translation)
    xyz=(np.array(verts)-O)/S-loc
    faces[first:]=[f[::-1] for f in faces[first:]]
    m.from_pydata(xyz.tolist(),[],faces);m.update()
    assert not m.validate(verbose=False)
    weights=[[] for g in a.vertex_groups];names=[g.name for g in a.vertex_groups]
    for pt in mesh.vertices:
        for g in pt.groups:weights[g.group].append((pt.index,g.weight))
    a.data=m
    for name,w in zip(names,weights):
        g=a.vertex_groups.get(name) or a.vertex_groups.new(name=name)
        assert g.index==names.index(name)
        one=[i for i,val in w if val==1]
        if one:g.add(one,1.,'REPLACE')
        for i,val in w:
            if val!=1:g.add([i],val,'REPLACE')
    a.vertex_groups['Head'].add(list(range(N,len(xyz))),1.,'REPLACE')
    m.materials.append(mesh.materials[0]);m.materials.append(mat('Inner cheeks • wine',(.126,.018,.024),.63,.05))
    for f in m.polygons:f.use_smooth=True;f.material_index=indices[f.index]
    cp=np.array(copies);scales=np.array(scale)
    for at in mesh.attributes:
        if at.domain!='POINT' or at.name.startswith('.') or at.name=='position':continue
        assert at.data_type in ('FLOAT','FLOAT_VECTOR')
        vec=at.data_type=='FLOAT_VECTOR';arr=np.empty(N*(3 if vec else 1),np.float32)
        at.data.foreach_get('vector' if vec else 'value',arr)
        attr(a,at.name,arr.reshape(-1,3)[cp]*scales[:,None] if vec else arr[cp]*scales)
    orig=np.empty(N*3,np.float32);old.key_blocks[0].data.foreach_get('co',orig)
    for k in old.key_blocks:
        p=orig.copy();k.data.foreach_get('co',p)
        b=a.shape_key_add(name=k.name,from_mix=False)
        b.data.foreach_set('co',np.asarray(xyz+(p-orig).reshape(-1,3)[cp]*scales[:,None],np.float32).ravel())
        b.value=k.value;b.slider_min=k.slider_min;b.slider_max=k.slider_max
        b.interpolation=k.interpolation;b.mute=k.mute;b.vertex_group=k.vertex_group
        if k.name!='Basis':b.relative_key=m.shape_keys.key_blocks[k.relative_key.name]
    # Check that unmodified cage vertices, all weights and old deltas survived.
    for i,pt in enumerate(mesh.vertices):
        assert [(g.group,g.weight) for g in pt.groups]==[(g.group,g.weight) for g in m.vertices[i].groups] or sorted((g.group,g.weight) for g in pt.groups)==sorted((g.group,g.weight) for g in m.vertices[i].groups)
    bm=bmesh.new();bm.from_mesh(m)
    flaws=[e.index for e in bm.edges if any(v.index>=N or MID<=v.index<=MID+J for v in e.verts)
           and not (e.is_manifold and e.is_contiguous) and any(v.co.x>1e-6 for v in e.verts)]
    for e in [e for e in bm.edges if e.index in flaws][:12]:
        print('bad',[(v.index,tuple(round(f,5) for f in v.co)) for v in e.verts],[[v.index for v in f.verts] for f in e.link_faces])
    bm.free()
    print('Seam',len(verts),len(faces)-first,'winding/manifold errors',flaws[:8],flush=True)
    assert not flaws
    mesh.name='19 | Archive • uncut body'
    return a
def newpart(name,vv,ff,m,sub=1):
    me=bpy.data.meshes.new(name)
    me.from_pydata(((np.array(vv)-O)/S).tolist(),[],ff)
    me.materials.append(m)
    ob=bpy.data.objects.new(name,me)
    bpy.data.collections['06 | Face • performance'].objects.link(ob)
    ob.parent=body().parent
    for f in me.polygons:f.use_smooth=True
    g=ob.vertex_groups.new(name='Head');g.add(list(range(len(vv))),1,'REPLACE')
    if sub:
        mod=ob.modifiers.new('Soft tooling','SUBSURF');mod.levels=sub;mod.render_levels=sub
    mod=ob.modifiers.new('16 | Volume skin','ARMATURE');mod.object=rig();mod.use_deform_preserve_volume=True
    return ob
def loft(V,F,rings):
    n=len(rings[0]);start=len(V)
    for i,r in enumerate(rings):
        k=len(V);V.extend(r)
        if i:
            for j in range(n):
                a=k+j;b=k+(j+1)%n;F.append([a-n,b-n,b,a])
    F.extend([list(reversed(range(start,start+n))),list(range(k,k+n))])
def spow(a,e=.56):return math.copysign(abs(a)**e,a)
def normal(ob):
    me=ob.data;bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    return ob
def dental():
    enamel=mat('Ivory • teeth',(.89,.73,.53),.38,.065)
    gum=mat('Inner gingiva',(.39,.081,.07),.54,.08)
    flesh=mat('Tongue • pressed rose',(.54,.097,.108),.49,.07)
    for lower in (False,True):
        V=[];F=[];s=-1 if lower else 1
        for side in (-1,1):
            x0=0
            for i,width in enumerate(([5.1,4.9,4.6,4.1,3.7] if lower else [6.25,5.4,4.7,3.95,3.25])):
                x=(x0+.5*width)*side;x0+=width-.08
                edge=(213.25 if lower else 212.3)+s*[0,-.24,-.60,-.92,-1.12][i]
                rings=[]
                for dz,r in [(0,.54),(.18,.87),(.64,1),(2.2,1.02),(5.4,1.03),(8,.94),(10,.70)]:
                    ring=[]
                    for j in range(16):
                        u=2*pi*j/16;xx=x+width*.498*r*spow(cos(u))
                        yy=696.1+lower*1.45+.022*xx**2+2.25*r*spow(sin(u))+.10*dz
                        ring.append((xx,yy,edge-s*dz))
                    rings.append(ring)
                loft(V,F,rings)
        tag0='Lower' if lower else 'Upper'
        normal(newpart('Teeth | '+tag0,V,F,enamel))
        V=[];F=[]
        loft(V,F,[[(x,697.9+lower+.021*x*x+2.9*cos(a*pi/8),212.7-s*(8.9+3.1*sin(a*pi/8))) for a in range(16)] for x in range(-22,23,2)])
        normal(newpart('Gum | '+tag0,V,F,gum))
    V=[];F=[];rings=[]
    for y,w,h,t in [(699,3,.7,218),(700,7,1.6,217.8),(702,11,2.2,217.5),(708,14,3,217.7),(718,16,3.8,218),(733,14,5,220),(739,9,4,220),(740,4,2,220)]:
        rings.append([(w*cos(a*pi/16),y,t+h*sin(a*pi/16)+.72*G(cos(a*pi/16)/.19)) for a in range(32)])
    loft(V,F,rings);normal(newpart('Tongue | Blade • dorsum',V,F,flesh,2))
def eye_fit():
    a=body();x,y,t=mixed(a).T
    d=6.3*G(((x-25)/13)**2)*G(((t-155)/8.5)**2)*smooth((744-y)/15)
    key(a,'22 | Orbit seat',np.column_stack((d*0,d,d*0)),1)
    eye=find('Eye |');p=pts(eye)
    delta=np.tile([3.,-2.,0.],(760,1))
    # Taper the globe into the bony orbit outside the exposed sclera.
    delta[:,1]+=14*smooth((np.hypot((p[:,0]-23)*.82,p[:,2]-155)-7.4)/6.6)
    key(eye,'22 | Seat in orbit',delta,1)
    lid=find('Lids |')
    p=pts(lid);new=[]
    for j in range(len(p)):
        i=j//48;ang=(j%48)*pi/24;u=sin(ang);v0=cos(ang)
        dx=u*[11.3,11.9,12.9,14,15.1,16.3,18][i]
        dz=-(7.0 if v0>0 else 5.95)*v0*(.85+.15*v0*v0)*[.95,1,1.15,1.33,1.55,1.78,2.12][i]-u*.88
        sph=716-sqrt(max(0,256-dx*dx-dz*dz))
        x1=26+dx
        surf=695.65+.0125*x1**2+.008*(dz+2)**2
        y1=min(sph-.95,surf-1.45)-[0,.5,.88,.56,.22,.05,-3.5][i]
        if i==5:y1=surf-.25
        if i==6:y1=surf+4.2
        new.append([x1,y1,155+dz])
    key(lid,'22 | Lid fit',np.array(new)-p,1)
    iris=mat('Iris • cocoa',(.058,.026,.014),.42)
    pup=mat('Pupil • warm ink',(.008,.005,.004),.32)
    glint=mat('Catchlight',(.99,.965,.879),.3)
    for label,rad,ma,off,t0,d in [('Iris',5.5,iris,0,154.3,.13),('Pupil',3.75,pup,0,154.3,.28),('Glint',1.06,glint,1.65,152,.47)]:
        V=[];F=[]
        for side in (-1,1):
            rings=[]
            for r in [.08,.57,.94,1,1.02]:
                row=[]
                for j in range(32):
                    a0=j*pi/16;x=rad*cos(a0)*r-side*.75+off;t=t0+r*rad*sin(a0)
                    row.append([side*26+x,716-sqrt(256-x*x-(t-155)**2)-d+(.6 if r>1 else 0),t])
                rings.append(row)
            loft(V,F,rings)
        normal(newpart('Gaze | '+label,V,F,ma))
def topology():
    assert Path(bpy.data.filepath).stem=='19_rig_refinement'
    sc.collection.children.link(bpy.data.collections.new('06 | Face • performance'))
    split();dental();eye_fit();stage();bpy.context.view_layer.update()
    archive('oral_'+tag,True)
    if 'quick' in argv:return
    for name in ['Face','Three','Side']:snap(name,name,300,326,3)
    shades(False);snap('bare','Eyes',420,270,5)
    body().hide_render=True
    for ob in sc.objects:
        if ob.name.startswith(('Lids','Eye |','Gaze |','Ear |')):ob.hide_render=True
    snap('inside','Cutaway',390,260,4)
if __name__=='__main__':topology()
