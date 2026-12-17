"""Loop-aware skinning. Maps the same anatomical coordinate fields to separate garments."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
from rig_review import world
from collections import defaultdict
REST='ME_Rest_m'
def coord_tree():
    # Before Armature, after all existing shape keys and tailoring. Object space
    # positions plus fixed object origins match the character-space metres in 14.
    g=bpy.data.node_groups.new('16 | Capture rest metres','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add(typ,x,y):
        a=g.nodes.new(typ);a.location=(x,y);return a
    link=g.links.new
    a=add('NodeGroupInput',-280,330);b=add('NodeGroupOutput',470,330)
    me=add('GeometryNodeSelfObject',-780,-100)
    origin=add('GeometryNodeObjectInfo',-580,-110)
    origin.transform_space='ORIGINAL'
    link(me.outputs[0],origin.inputs['Object'])
    pos=add('GeometryNodeInputPosition',-580,50)
    plus=add('ShaderNodeVectorMath',-223,65);plus.operation='ADD'
    link(pos.outputs[0],plus.inputs[0]);link(origin.outputs['Location'],plus.inputs[1])
    s=add('GeometryNodeStoreNamedAttribute',120,330)
    s.domain='POINT';s.data_type='FLOAT_VECTOR';s.inputs['Name'].default_value=REST
    link(a.outputs[0],s.inputs[0]);link(plus.outputs[0],s.inputs['Value']);link(s.outputs[0],b.inputs[0])
    return g
def anchor():
    for m in {o.active_material for o in parts()}:
        nt=m.node_tree
        for n in list(nt.nodes):
            if n.type!='TEX_COORD' or not n.outputs['Object'].is_linked:continue
            assert n.object==bpy.data.objects[CHAR]
            a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=REST
            a.location=n.location;a.label='16 | Unposed metres';a.width=178
            for l in list(n.outputs['Object'].links):nt.links.new(a.outputs['Vector'],l.to_socket)
            nt.nodes.remove(n)
def weights(o):
    # Mirrored cages receive only the authored side. Mirror swaps named groups.
    name=o.name;c=o.users_collection[0].name[:3]
    x0,y,t=pts(o).T;x=abs(x0)
    n=len(x);i=np.arange(n)
    if c.startswith(('02','03')):return {'Head':np.ones(n)}
    if name.startswith('Nail'):return {'Thumb3.L':np.ones(n)}
    w=defaultdict(lambda:np.zeros(n))
    def mix(a,b,k):return a+(b-a)*k
    def joint(f,a,b):return smooth((f-a)/(b-a))
    def put(b,a):w[b]+=a
    def side(b,a):
        if any(m.type=='MIRROR' for m in o.modifiers):put(b+'.L',a)
        else:
            put(b+'.L',a*(x0>=0));put(b+'.R',a*(x0<0))
    def torso(m):
        hd=joint(t,268,231)
        nk=joint(t,299,262)
        chest=joint(t,444,363)
        mid=joint(t,500,406)
        low=joint(t,558,472)
        if c.startswith('04'):hd=nk=0.
        shoulder=joint(x,39,113)*joint(t,399,319)*joint(t,252,289)
        shoulder*=.66 if c!='04c' else .22
        side('Clavicle',m*shoulder)
        m=m*(1-shoulder)
        put('Head',m*hd);put('Neck',m*nk*(1-hd))
        put('Chest',m*chest*(1-nk))
        put('SpineUpper',m*(1-chest)*mid)
        put('Spine',m*(1-chest)*(1-mid)*low);put('Pelvis',m*(1-chest)*(1-mid)*(1-low))
    def arm(m):
        cap=(t-322)+.62*(x-102)
        # Accepted 182. More aggressive deltoid lift in 183 opened the axilla.
        a=joint(cap,-24,63)
        # A longer weight transition on the sleeve distributes compression
        # across several elbow loops, not just across the anatomical hinge.
        d=43
        e=joint((t-437)+.356*(x-141)-.13*(y-785),-d,d)
        k=joint((t-554)+.37*(x-187)-.15*(y-751),-20,20)
        if c=='04d':k=k*.13
        side('Hand',m*k)
        side('Forearm',m*e*(1-k))
        side('UpperArm',m*a*(1-e))
        torso(m*(1-a))
    def leg(m):
        hip=joint(t+np.minimum(9,x*.14),548,637)
        if c=='04e':hip*=.82+.18*joint(t,595,656)
        knee=joint(t+.045*(x-58)+.056*(y-757),696,814)
        foot=joint(t-.16*(y-775),895,956)
        if c=='04e':foot*=.54
        toe=joint(y+.13*(x-77),724,680) if c!='04e' else 0.
        if c=='04f':hip=knee=foot=np.ones(n)
        put('Pelvis',m*(1-hip))
        side('Thigh',m*hip*(1-knee))
        side('Shin',m*knee*(1-foot))
        side('Foot',m*foot*(1-toe))
        side('Toe',m*foot*toe)
    def finger(label,m,start,b,c1):
        first=joint(t,start-6,start+6);second=joint(t,b-8,b+8);tip=joint(t,c1-6,c1+6)
        side('Hand',m*(1-first))
        side(label+'1',m*(first-second));side(label+'2',m*(second-tip));side(label+'3',m*tip)
    if name.startswith('Anatomy'):
        assert n==26146 and x[-800]<100
        # Tail of cage: 40x20 leg, crotch bridge, 4x80 digit loops,
        # 34 web points, 7x18 thumb and 16x34 arm minus six unused vertices.
        end=n-7  # seven inseam vertices were added AFTER closing the digits
        lo=end-1818;hi=end-1280
        assert 310<t[lo]<340 and 575<t[hi]<598,(t[lo],t[hi])
        arm((i>=lo)&(i<hi))
        finger('Thumb',(i>=hi)&(i<end-1154),579,593,609)
        side('Hand',(i>=end-1154)&(i<end-1120))
        for j,d in enumerate(digits):
            base=end-1120+j*80
            start=603 if j in (0,3) else 606
            L=[652,658,656,648][j]-start
            finger(d,(i>=base)&(i<base+80),start,start+.44*L,start+.76*L)
        # Distribute a narrow shoulder belt over the shared axillary seam.
        shoulder=(i<lo)*joint(x,72,104)*joint(t,399,363)*joint(t,286,318)*.53
        arm(shoulder)
        torso((i<lo)*(t<548)-shoulder)
        leg((i>=n-807)|((i<lo)&(t>=548)))
    elif c in ('04e','04f'):leg(np.ones(n))
    elif c=='04d' and not name.startswith('Shoulder | seam'):arm(np.ones(n))
    else:
        # The front waistband rides up with the corresponding raised thigh,
        # but does not pull the side seams or rear panel along with it.
        lift=.36*joint(t,484,568)*joint(x,14,46)*joint(y,772,698)
        side('Thigh',lift)
        torso(1.-lift)
    w={b:np.maximum(0,a) for b,a in w.items() if np.any(a>1e-6)}
    total=sum(w.values())
    assert total.min()>.995 and total.max()<1.005,(name,total.min(),total.max())
    # Rigid local hardware. These use the averaged frame at the sewn centre.
    hardware=any(k in name for k in (' | stud',' | tack',' | eyelet'))
    for b in w:
        w[b]/=total
        if hardware:w[b][:]=w[b].mean()
    return w
def paint(o,w):
    mirror=any(m.type=='MIRROR' for m in o.modifiers)
    for name,a in w.items():
        assert name in rig().data.bones,name
        g=o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
        if mirror and name.endswith('.L') and not o.vertex_groups.get(name[:-1]+'R'):
            o.vertex_groups.new(name=name[:-1]+'R')
        full=np.flatnonzero(a>.999999)
        if len(full):g.add(full.tolist(),1.,'REPLACE')
        for j in np.flatnonzero((a>1.e-6)&(a<=.999999)):g.add([int(j)],float(a[j]),'REPLACE')
def skin():
    mode('OBJECT')
    g=coord_tree();anchor()
    o=body()
    p=pts(o);x,y,t=p.T;d=np.zeros_like(p)
    # Optional clearance on covered, inner flesh only. It can be turned off
    # when editing the nude base mesh. Never change fingers, skull or joints.
    k=(.265*G((t-445)/44)+.087*G((t-497)/44))*smooth((x-87)/20)
    d[:,0]=-k*(x-(141+.39*(t-437)))
    d[:,1]=-k*(y-(784-.147*(t-437)))
    d[:,1]-=3.8*G((t-373)/43)*smooth((y-771)/31)*smooth((104-x)/32)
    delta_key(o,'16 | Under sleeve clearance',d)
    o.active_shape_key_index=o.data.shape_keys.key_blocks.find('Smile | cheek + corner')
    for o in parts():
        assert np.allclose(np.asarray(o.matrix_world)[:3,:3],np.eye(3),atol=1e-6)
        paint(o,weights(o))
        if any(n.type=='ATTRIBUTE' and n.attribute_name==REST for n in o.active_material.node_tree.nodes):
            m=o.modifiers.new('16 | Rest coordinate','NODES');m.node_group=g
        m=o.modifiers.new('16 | Volume skin','ARMATURE');m.object=rig()
        m.use_deform_preserve_volume=True;m.use_vertex_groups=True;m.use_bone_envelopes=False
    bpy.context.view_layer.update()
def verify():
    dg=bpy.context.evaluated_depsgraph_get()
    errs=[];delta=0;count=0
    for o in parts():
        e=o.evaluated_get(dg);me=e.data
        groups={g.index:g.name for g in o.vertex_groups if g.name in rig().data.bones}
        for j in range(0,len(me.vertices),max(1,len(me.vertices)//180)):
            vtx=me.vertices[j];a=sum(g.weight for g in vtx.groups if g.group in groups)
            if abs(a-1)>.002:errs.append((o.name,j,a));break
        if REST in me.attributes:
            count+=1
            arr=np.empty(len(me.vertices)*3,np.float32)
            me.attributes[REST].data.foreach_get('vector',arr)
            d=np.max(abs(arr.reshape(-1,3)-(world(e)-[0,766,1003])/[980,980,-980]))
            delta=max(delta,d)
    print('Weight check',errs[:10],'count',len(errs),'anchored',count,'max rest error',delta,flush=True)
    assert not errs and count>170 and delta<.00002
if __name__=='__main__':
    assert Path(bpy.data.filepath).stem=='15_skeleton'
    skin();verify()
    archive('skin_'+tag,True)
    for cam in ('front','right','right45'):shot(cam,336,672,4,cam)
    shot('bust',446,446,6,'bust')
