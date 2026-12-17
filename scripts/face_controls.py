"""Pose-independent clay face. Dials -> bounded mixer -> shape keys + paired corrections."""
from face_build import *
BOARD='FACE | 01 • Expression controls'
MIX='FACE | 02 • Phoneme mixer'
CONTROLS=('Brow_Up_L Brow_Up_R Brow_Down_L Brow_Down_R Brow_Inner_Up Blink_L Blink_R Eye_Wide Eye_Squint '
          'Jaw_Open Mouth_Close Smile Smile_L Smile_R Frown_L Frown_R Mouth_Wide Mouth_Pucker Mouth_Round '
          'Cheek_Raise Cheek_Puff Lip_Lift Lip_Drop Tongue_Tip Lip_Bite').split()
VISES=['Rest','AA','EE','OH','OU','MBP','FV','L','CH']
TALK={
 'AA':dict(Jaw_Open=.98,Lip_Lift=.38,Mouth_Wide=.14,Cheek_Raise=.08),
 'EE':dict(Jaw_Open=.14,Mouth_Wide=.96,Lip_Lift=.82,Lip_Drop=.37,Smile=.36,Cheek_Raise=.30),
 'OH':dict(Jaw_Open=.81,Mouth_Round=.93,Mouth_Pucker=.19,Cheek_Puff=.18),
 'OU':dict(Jaw_Open=.24,Mouth_Pucker=.96,Mouth_Round=.68,Cheek_Puff=.28),
 'MBP':dict(Mouth_Close=1,Mouth_Pucker=.24,Cheek_Puff=.2),
 'FV':dict(Jaw_Open=.12,Lip_Lift=.92,Lip_Bite=.93,Mouth_Wide=.24),
 'L':dict(Jaw_Open=.56,Tongue_Tip=1,Lip_Lift=.47,Mouth_Wide=.22,Cheek_Raise=.16),
 'CH':dict(Jaw_Open=.08,Lip_Lift=.56,Lip_Drop=.51,Mouth_Pucker=.44,Cheek_Raise=.2)}
def board():return bpy.data.objects[BOARD]
def mix():return bpy.data.objects[MIX]
def prop(s):return '["'+s+'"]'
def drive(to,path,source,expr,variables):
    f=to.driver_add(path)
    d=f.driver;d.type='SCRIPTED'
    for var,label in variables.items():
        v=d.variables.new();v.name=var;v.type='SINGLE_PROP'
        v.targets[0].id=source;v.targets[0].data_path=prop(label)
    d.expression=expr
    return f
def control_board():
    for name in (BOARD,MIX):
        ob=bpy.data.objects.new(name,None)
        bpy.data.collections['06 | Face • performance'].objects.link(ob)
        ob.empty_display_size=.028;ob.empty_display_type='CIRCLE'
        ob.location=(.19,-.095,.844);ob.rotation_euler[0]=math.pi/2
        ob.hide_render=True;ob.show_name=True
        ob.lock_location=ob.lock_rotation=ob.lock_scale=(True,True,True)
    ctrl=board();hub=mix();hub.hide_set(True)
    for k in CONTROLS+VISES:
        ctrl[k]=0.
        description={'Rest':'Fade all phonemes to rest; manual controls remain active',
          'Smile':'Legacy cheek + corner key; reserves headroom for single-sided smiles',
          'Mouth_Close':'Seal lips against an open jaw; compress at rest'}.get(k,k.replace('_',' ')+' | 0 neutral · 1 full')
        ctrl.id_properties_ui(k).update(min=0.,max=1.,soft_min=0.,soft_max=1.,default=0.,description=description)
        if k in VISES:continue
        hub[k]=0.
        terms=[(j,TALK[v][k]) for j,v in enumerate(VISES[1:]) if k in TALK[v]]
        params={'a':k};expr='a'
        if terms:
            params.update({'v'+str(j):v for j,v in enumerate(VISES[1:])});params['r']='Rest'
            expr='min(1,a+(1-r)*('+'+'.join('%s*v%d'%(c,j) for j,c in terms)+')/max(1,'+'+'.join('v'+str(j) for j in range(8))+'))'
        drive(hub,prop(k),ctrl,expr,params)
    bpy.context.view_layer.update()
def select_board():
    mode('OBJECT');bpy.ops.object.select_all(action='DESELECT')
    c=board();c.select_set(True);bpy.context.view_layer.objects.active=c
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='PROPERTIES':
                try:ar.spaces.active.context='OBJECT'
                except:pass
def dial(k,name,expr='a',extra=None):
    args={'a':name};args.update(extra or {})
    drive(k,'value',mix(),expr,args)
def unit(o,name,d,**kw):
    k=key(o,name,d);dial(k,name,**kw)
def pin_center(ob):
    # Keep Mirror seam topology constant. Nonzero tails of a corner field
    # must never move a centre vertex away from the X=0 merge plane.
    blocks=ob.data.shape_keys.key_blocks
    coords=np.empty(len(ob.data.vertices)*3,np.float32)
    blocks[0].data.foreach_get('co',coords)
    ids=np.flatnonzero(abs(coords[::3])<1.e-7)*3
    changed={}
    for k in list(blocks)[8:]:
        k.data.foreach_get('co',coords)
        mm=np.max(abs(coords[ids]))*1000
        if mm>1.e-6:changed[k.name]=round(float(mm),5)
        coords[ids]=0.
        k.data.foreach_set('co',coords)
    print('Centre pin mm',changed,flush=True)
    ob.data.update()
def paired(o,items):
    # L and R share the half-cage. Keys store half of the common field.
    # After Mirror, a signed (L-R)/2 vector restores each independent side.
    g=bpy.data.node_groups.new('23 | Differential • '+o.name.split(' |')[0],'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    mod=o.modifiers.new('23 | L + R • split after mirror','NODES');mod.node_group=g
    o.modifiers.move(len(o.modifiers)-1,1)
    def node(typ,x,y):
        a=g.nodes.new(typ);a.location=(x,y);return a
    link=g.links.new
    gi=node('NodeGroupInput',-1060,470)
    go=node('NodeGroupOutput',590,470)
    pos=node('GeometryNodeInputPosition',-1080,130)
    sep=node('ShaderNodeSeparateXYZ',-889,130)
    sign=node('ShaderNodeMath',-694,130);sign.operation='GREATER_THAN'
    sign.inputs[1].default_value=-o.location.x
    link(pos.outputs[0],sep.inputs[0]);link(sep.outputs[0],sign.inputs[0])
    last=gi.outputs[0]
    for i,(name,d) in enumerate(items):
        extra={'s':'Smile'} if name=='Smile' else {}
        gate='*(1-s)' if extra else ''
        for side in 'LR':
            unit(o,name+'_'+side,d*.5,expr='a'+gate,extra=extra)
        x=-330+i*365
        val=node('ShaderNodeValue',x,206);val.label=name+' L−R'
        drive(val.outputs[0],'default_value',mix(),'(a-b)'+gate,{'a':name+'_L','b':name+'_R',**extra})
        a=node('GeometryNodeSwitch',x,-40);a.input_type='VECTOR'
        link(sign.outputs[0],a.inputs['Switch'])
        for s in range(2):
            vec=d*.5/S*(np.array([1,-1,-1]) if not s else 1)
            if o==body():vec=vec*smooth(pts(o)[:,0:1]/10)
            label='23 • '+name+('L' if s else 'R')
            attr(o,label,vec)
            r=node('GeometryNodeInputNamedAttribute',x,-260-s*185)
            r.data_type='FLOAT_VECTOR';r.inputs['Name'].default_value=label
            link(r.outputs['Attribute'],a.inputs['True' if s else 'False'])
        scale=node('ShaderNodeVectorMath',x+166,210);scale.operation='SCALE'
        link(a.outputs[0],scale.inputs[0]);link(val.outputs[0],scale.inputs['Scale'])
        setp=node('GeometryNodeSetPosition',x+166,470)
        link(last,setp.inputs[0]);link(scale.outputs[0],setp.inputs['Offset'])
        last=setp.outputs[0]
    link(last,go.inputs[0])
def set_face(v):
    c=board()
    for k in CONTROLS+VISES:
        c[k]=float(v.get(k,0))
    c.update_tag();bpy.context.view_layer.update()
def freeze(o):
    # Keep tactile polymer texture in rest space even during speech, on both sides.
    m=next(m for m in o.modifiers if m.name.startswith('16 | Rest'))
    g=m.node_group.copy();m.node_group=g;g.name='23 | Unposed clay • '+o.name.split(' |')[0]
    store=next(s for s in g.nodes if s.bl_idname=='GeometryNodeStoreNamedAttribute')
    plus=store.inputs['Value'].links[0].from_node
    ref=(mixed(o)-O)/S
    for i in range(2):
        name='23 | Neutral '+str(i);attr(o,name,ref*[1 if i else -1,1,1])
    def node(t,x,y):
        n=g.nodes.new(t);n.location=(x,y);return n
    sep=node('ShaderNodeSeparateXYZ',20,-50);cmp=node('ShaderNodeMath',220,-50);cmp.operation='GREATER_THAN'
    sw=node('GeometryNodeSwitch',450,-40);sw.input_type='VECTOR'
    store.location.x=710
    for n in g.nodes:
        if n.type=='GROUP_OUTPUT':n.location.x=990
    link=g.links.new;link(plus.outputs[0],sep.inputs[0]);link(sep.outputs[0],cmp.inputs[0]);cmp.inputs[1].default_value=0
    link(cmp.outputs[0],sw.inputs['Switch'])
    for i in range(2):
        n=node('GeometryNodeInputNamedAttribute',200,-240-200*i);n.data_type='FLOAT_VECTOR'
        n.inputs['Name'].default_value='23 | Neutral '+str(i)
        link(n.outputs['Attribute'],sw.inputs['True' if i else 'False'])
    link(sw.outputs[0],store.inputs['Value'])

def rest_side(o):
    # Record the hemisphere on the mirrored cage, before hand pressure can
    # move a central pore across x=0. Do not switch hemisphere per shaded point.
    stage=next(m for m in o.modifiers if m.name.startswith('23 | L + R')).node_group
    store=stage.nodes.new('GeometryNodeStoreNamedAttribute')
    store.data_type='FLOAT_VECTOR';store.domain='POINT';store.location=(540,470)
    store.inputs['Name'].default_value='23 | Fixed metres'
    old=next(n for n in stage.nodes if n.type=='GROUP_OUTPUT')
    old.location.x=900
    stage.links.new(old.inputs[0].links[0].from_socket,store.inputs[0])
    stage.links.new(store.outputs[0],old.inputs[0])
    sw=stage.nodes.new('GeometryNodeSwitch');sw.input_type='VECTOR';sw.location=(545,175)
    comp=next(n for n in stage.nodes if n.bl_idname=='ShaderNodeMath')
    stage.links.new(comp.outputs[0],sw.inputs['Switch'])
    for i in range(2):
        n=stage.nodes.new('GeometryNodeInputNamedAttribute');n.data_type='FLOAT_VECTOR'
        n.inputs['Name'].default_value='23 | Neutral '+str(i);n.location=(500,-80-i*215)
        stage.links.new(n.outputs['Attribute'],sw.inputs['True' if i else 'False'])
    stage.links.new(sw.outputs[0],store.inputs['Value'])
    g=next(m for m in o.modifiers if m.name.startswith('16 | Rest')).node_group
    target=next(n for n in g.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute')
    n=g.nodes.new('GeometryNodeInputNamedAttribute');n.data_type='FLOAT_VECTOR'
    n.inputs['Name'].default_value='23 | Fixed metres';n.location=(435,310)
    g.links.new(n.outputs['Attribute'],target.inputs['Value'])
def eyebrows():
    a=find('Brow |');freeze(a)
    x,y,t=mixed(a).T
    inner=smooth((40-x)/28);hi=G((x-23)/22)
    def motion(dx,dt):return np.column_stack((dx,.028*x*dx-.085*dt,dt))
    paired(a,[('Brow_Up',motion(.66*hi,-(3.6+7*hi))),('Brow_Down',motion(-2*inner,-2.35+11.1*inner))])
    unit(a,'Brow_Inner_Up',motion(1.4*inner,-7.3*inner))
    a=find('Lids |');freeze(a)
    p=mixed(a);x,y,t=p.T
    row=np.arange(len(x))//48;u=np.sin(np.arange(len(x))*pi/24)
    def lid(target):
        dt=(target-t)*np.take([1,1,.86,.62,.34,.12,0],row)
        # arc travels over the globe, rather than through it
        bulge=np.sqrt(np.maximum(0,256-(x-26)**2-(t+dt-155)**2))-np.sqrt(np.maximum(0,256-(x-26)**2-(t-155)**2))
        dy=-np.clip(bulge,-1.2,3.6)
        return np.column_stack((0*x,dy,dt))
    seam=156.4-u*.9-.66*u*u
    paired(a,[('Blink',lid(seam+.29*np.sign(seam-t)))])
    unit(a,'Eye_Wide',lid(t+.39*(t-155+u*.88)),expr='a*(1-max(l,r))',extra={'l':'Blink_L','r':'Blink_R'})
    unit(a,'Eye_Squint',lid(t+.62*(seam-1-t)),expr='a*(1-max(l,r))',extra={'l':'Blink_L','r':'Blink_R'})

def mouth():
    a=body()
    # Recess wet lip return behind the rolling lip volume. The outermost
    # crease stays on the source mesh; lower vestibule wraps behind the teeth.
    fit=np.zeros_like(pts(a))
    for i,w in enumerate([.5,2.5,6.8,10,9,6,3,2,1,0]):
        begin=N+J+i*(2*J+1)
        for r0 in range(2*J+1):
            fit[begin+r0,1]=w*(.34+.66*sin(pi*r0/(2*J))**2+.23*(r0>=J))
    key(a,'23 | Labial vestibule',fit,1);freeze(a)
    p=pts(a);n=len(p)
    # Parameterize the pocket by its own parent lip, fading towards the throat.
    source=np.arange(n);fall=np.ones(n);source[N:N+J]=np.arange(MID,MID+J)
    for i,w in enumerate([1,.97,.92,.78,.50,.28,.16,.08,.035,.015]):
        a0=N+J+i*(2*J+1)
        source[a0:a0+2*J+1]=MID+np.minimum(np.arange(2*J+1),np.arange(2*J,-1,-1))
        fall[a0:a0+2*J+1]=w
    source[-1]=MID;fall[-1]=0
    x,y,t=p[source].T
    x=x.copy();t=t.copy()
    idx=np.arange(n)
    grid=(idx>=MID-129*26)&(idx<MID+129*26)&(idx%129<32)
    influence=smooth((13-np.abs((idx//129)-(MID//129))*.5)/6)
    x[grid]+=((idx[grid]%129)*1.326-x[grid])*influence[grid]
    t[grid]=210+((idx[grid]//129)-(MID//129))*.5
    x[N:]=x[source[N:]]
    lower=t>210.16
    lower[MID:MID+J+1]=False;lower[N:N+J]=True
    lower[N+J:]=(np.arange(n-N-J)%(2*J+1)>J)
    t[MID:MID+J+1]=210;t[N:]=210
    f=smooth((757-y)/38)*fall
    def spot(xx,tt,w,h):return G((x-xx)/w)*G((t-tt)/h)
    def vec(dx,dy,dz):return np.column_stack((x*0+dx,x*0+dy,x*0+dz))*f[:,None]
    # Jaw pivot near ear. Taper lip separation to zero precisely at commissures.
    j=smooth((t-189)/43)
    arc=np.maximum(0,1-(x/(1.326*J))**2)**.585
    around=G((t-210)/16)
    peri=G((x/27)**2)*around
    base=14.6*j*G((x/51)**2)*smooth((277-t)/34)
    jaw=base+around*arc*np.where(lower,10.1,-8.35)-2.25*peri
    # Upper return fixed, lower follows rotating mandible (away from camera).
    shift=3.9*j+1.65*around*arc*np.where(lower,1,-1)
    mask=smooth((t-181)/15)*smooth((272-t)/23)*smooth((62-x)/24)
    A=vec(-.046*x*peri,shift*mask,jaw*mask)
    unit(a,'Jaw_Open',A)
    seal=vec(.028*x*peri,-1.4*peri,(-.095*np.sign(t-210))*around*arc+.75*peri)
    seal-=A*(around*G((x/27)**2))[:,None]*.02
    unit(a,'Mouth_Close',seal)
    # Bilabial contact is multiplicative, not a constant subtractive offset.
    # Bring both returns to a shared intermediate height while chin stays down.
    close=vec(.046*x*peri,arc*around*np.where(lower,-1.65,1.65),-np.where(lower,10.1,-8.35)*around*arc)
    k=key(a,'Seal | jaw compensation',close)
    drive(k,'value',mix(),'a*b',{'a':'Mouth_Close','b':'Jaw_Open'})
    smile_key=smile()
    dial(smile_key,'Smile')
    smile_key.value=0
    legacy=np.empty(3*n,np.float32);ref=legacy.copy()
    smile_key.data.foreach_get('co',legacy)
    a.data.shape_keys.key_blocks[0].data.foreach_get('co',ref)
    corner=spot(22,210,12,11)
    old=(legacy-ref).reshape(-1,3)*S
    snarl=vec(.59*corner,-.49*corner+2.2*spot(31,180,15,10),-2.45*corner-1.25*spot(32,198,13,14)+.7*spot(30,180,15,9))
    paired(a,[('Smile',old+snarl),('Frown',vec(-1.7*corner,1.1*corner,6.6*corner+1.35*spot(34,207,13,14)))])
    k=key(a,'Lift | legacy smile return',snarl)
    dial(k,'Smile')
    width=G((x/28)**2)*G((t-210)/17)
    unit(a,'Mouth_Wide',vec(.275*x*width,1.45*width,.82*arc*around*np.where(lower,1,-1)-1.4*corner))
    unit(a,'Mouth_Pucker',vec(-.33*x*width,-6.5*width-1.2*peri,1.38*peri-1.21*corner))
    unit(a,'Mouth_Round',vec(-.31*x*width,-3.45*width,1.3*arc*around*np.where(lower,1,-1)+.9*corner))
    low=smooth((t-179)/14)
    unit(a,'Cheek_Raise',vec(.96*spot(32,189,15,16),-2.3*spot(32,194,16,14)*low,-3.5*spot(33,195,15,16)*low))
    unit(a,'Cheek_Puff',vec(4.6*spot(42,205,13,19),-5.3*spot(35,205,14,18),1.7*spot(34,212,16,18)))
    press=dict(expr='a*(1-c)',extra={'c':'Mouth_Close'})
    unit(a,'Lip_Lift',vec(.04*x*peri,-1.25*peri,-6.6*arc*G((t-210)/11)*(~lower)-1.7*spot(23,201,14,12)),**press)
    unit(a,'Lip_Drop',vec(0,.81*peri,6.9*arc*around*lower+1.7*spot(4,228,19,12)),**press)
    unit(a,'Lip_Bite',vec(0,4.55*arc*G((t-210)/5)*lower,-1.07*arc*around*lower),**press)
    # Labial rounding is strongest around the inner wet line. Slide the
    # corners in, without squeezing the chin. This is speech-specific.
    for phone,ex,down,open0 in [('OH',.19,2.15,.67),('OU',.245,1.8,1.40)]:
        d=vec(-ex*x*width,-1.5*width,(down+open0*np.where(lower,1,-1))*arc*around)
        k=key(a,phone+' | rounded return',d)
        drive(k,'value',board(),'(1-r)*a/max(1,a+b+c+d+e+f+g+h)',{'r':'Rest','a':phone,**dict(zip('bcdefgh',[name for name in VISES[1:] if name!=phone]))})
    for ob in (find('Teeth | Lower'),find('Gum | Lower'),find('Tongue |')):
        x,y,t=pts(ob).T
        blade=ob.name.startswith('Tongue')
        gain=(.47-.13*smooth((y-704)/30)) if blade else 1
        unit(ob,'Jaw_Open',np.column_stack((x*0,3.7+0*x,(15.65-(y-696)*.13)*gain)))
        if not blade:
            unit(ob,'Lip_Bite',np.column_stack((x*0,2.05+1.3*smooth((t-214)/5),x*0)),**press)
        if blade:
            al=G((y-700)/11)*G((x/12)**2)
            unit(ob,'Tongue_Tip',np.column_stack((-.12*x*al,-.82*al,-8.86*al)),expr='a*min(1,b*2)',extra={'b':'Jaw_Open'})
    for name,tint,strength in [('22 | Tongue • pressed rose',(.65,.105,.12,1),.32),('22 | Inner cheeks • wine',(.3,.027,.025,1),.072)]:
        node=bpy.data.materials[name].node_tree.nodes.get('Principled BSDF')
        node.inputs['Emission Color'].default_value=tint;node.inputs['Emission Strength'].default_value=strength
def build():
    control_board();eyebrows();mouth();pin_center(body());rest_side(body())
    body()['Expression guide']='23 | Animate FACE 01 custom properties, not driven keys.'
    set_face({});select_board()
    print('Controls',len(CONTROLS),'visemes',len(VISES),'body keys',len(body().data.shape_keys.key_blocks))
    for k in ('Smile_L','Smile_R','Brow_Up_L','Blink_R','AA','Rest'):
        set_face({k:1})
        print(k,'jaw',mix()['Jaw_Open'],'smile',mix()['Smile_L'],'brow',find('Brow |').data.shape_keys.key_blocks['Brow_Up_L'].value,
              'blink',find('Lids |').data.shape_keys.key_blocks['Blink_R'].value,flush=True)
    set_face({})
def drivers():
    bad=[];total=0
    for block in [*bpy.data.objects,*bpy.data.shape_keys,*bpy.data.node_groups]:
        if not block.animation_data:continue
        for c in block.animation_data.drivers:
            total+=1
            if not c.is_valid or not c.driver.is_valid:bad.append((block.name,c.data_path))
    print('Drivers checked:',total,'invalid:',bad[:16],flush=True)
    assert not bad
