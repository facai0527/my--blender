"""13 • warm book light, narrow cool kicker and a glossy-ray window in the World."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tune_clay import *
from art_forms import smile,find,mixed

def area(name,where,aim,energy,size,color,strip=None,show=True):
    o=bpy.data.objects.get(name)
    if o is None:
        o=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'))
        bpy.data.collections['00 | Studio'].objects.link(o)
        o.hide_set(True)
    o.location=where
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.energy=energy;o.data.color=color
    o.data.shape='DISK' if strip is None else 'RECTANGLE'
    o.data.size=size
    if strip is not None:o.data.size_y=strip
    o.visible_glossy=show

def environment():
    nt=sc.world.node_tree
    def n(typ,title,x,y):
        a=nt.nodes.new('ShaderNode'+typ);a.label=title;a.location=(x,y)
        return a
    def get(label):return next(a for a in nt.nodes if a.label==label)
    sky=get('Satin • reflector bank')
    put('9fd2ed',sky.inputs[0])
    ambient=get('Neutral bounce')
    put('fcf8ef',ambient.inputs[0]);put(.216,ambient.inputs[1])
    tc=get('Environment direction')
    tc.location=(-2650,-430)
    # Distort the angular outlines, never the pixel image or the object shader.
    lattice=n('TexNoise','Ripples in tracing cloth',-2390,-780)
    put(tc.outputs['Generated'],lattice.inputs[0])
    for inp,val in [('Scale',9.7),('Detail',1.75),('Roughness',.54)]:put(val,lattice.inputs[inp])
    def vec(title,op,a,b,x,y):
        v=n('VectorMath',title,x,y);v.operation=op
        put(a,v.inputs[0]);put(b,v.inputs[1]);return v.outputs[0]
    offset=vec('Offset','SUBTRACT',lattice.outputs['Color'],(.5,.5,.5),-2150,-460)
    warp=vec('Torn scrim edges','MULTIPLY',offset,(.32,.245,.35),-1930,-460)
    angular=vec('Window coordinate','ADD',tc.outputs['Generated'],warp,-1710,-230)
    for i,(deg,z,size,pow) in enumerate([
        (-104,.12,(3.3,5.,6.),2.55),(-58,.095,(3.6,3.6,7.1),.95),
        (-10,.111,(4.6,4.4,7.3),11.4),(35,.131,(4.9,4.7,7.3),11.8),
        (66,.013,(5.8,7.,9.2),.64),(128,.14,(3.,4.,7.),2.9)]):
        box=get('Panel %d • centre'%(i+1))
        a=math.radians(deg)
        put(angular,box.inputs[0])
        put((math.sin(a),-math.cos(a),z),box.inputs[1])
        aspect=box.outputs[0].links[0].to_node
        put(size,aspect.inputs[1])
        fade=aspect.outputs[0].links[0].to_node.outputs['Value'].links[0].to_node
        for key,val in [('From Min',.57),('From Max',1.15),('To Min',pow),('To Max',.195)]:
            put(val,fade.inputs[key])
    paper=get('Warm grey cyclorama')
    paper.label='Sage | soft painted sweep'
    grad=vec('Off-axis pool','DISTANCE',tc.outputs['Window'],(.62,.48,0.),-1370,730)
    ramp=n('ValToRGB','Sage • centre to falloff',-792,727)
    put(grad.node.outputs['Value'],ramp.inputs[0])
    for el,col,k in zip(ramp.color_ramp.elements,('cfd4af','a4b392'),(.08,.82)):
        el.color=rgb(col);el.position=k
    put(ramp.outputs[0],paper.inputs[0])
    put(1.94,paper.inputs[1])
    m=bpy.data.materials['Studio • shadow paper']
    for a in m.node_tree.nodes:
        if a.type=='AMBIENT_OCCLUSION':put('b5c29f',a.inputs['Color'])
        if a.type=='EMISSION':put(1.94,a.inputs['Strength'])
def portrait():
    camera('E',-7,0,748,196,386,-4)
    o=bpy.data.objects['Test | E']
    o.data.type='PERSP';o.data.lens=85;o.data.sensor_fit='VERTICAL';o.data.sensor_height=36
    o.data.dof.use_dof=False
    target=Vector((0,-18,807))/980
    o.location=target+(o.location-target).normalized()*.92
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    o.rotation_euler.rotate_axis('Z',math.radians(-2.65))
    camera('A',0,0,766,193,371,0)
    camera('B',45,0,772,150,277)
    camera('C',90,0,777,153,292)
    camera('D',0,0,766,513,1040)
def shot(view,w,h,s):
    sc.camera=bpy.data.objects['Test | '+view]
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=s
    sc.render.filepath=str(out/(view+'.png'))
    bpy.ops.render.render(write_still=True)

def finish_portrait():
    # Short blunt marks in the eyebrows; compress the inner tips into the brow.
    b=find('Brow')
    p=pts(b).reshape(-1,12,3)
    v=p-p.mean(1)[:,None,:]
    x,y,t=p.transpose(2,0,1)
    d=v*(.12*np.sin(x*1.1+.47*t)+.09*np.sin(t*1.94-.6*x)+.091*G((x-23)/14))[:,:,None]
    d[:,:,0]-=.41*(t-126)*G((x-14)/6)
    d[:,:,1]+=.37*np.sin(x*.69+t*.48)-.52*G((x-20)/8)
    delta_key(b,'11 | Pressed arch',d.reshape(-1,3))
    setting(1,'01 | Cheek & tip warmth',1,'ffbb8e')
    setting(1,'01 | Cheek & tip warmth',2,'fa7859')
    setting(1,'Micro pigment • pigment',0,.36)
    setting(1,'Soft grain','Strength',.142)
    setting(1,'Powder pressed into clay','Distance',.000155)
    setting(5,'Natural batch variation',2,'382b25')
    setting(5,'Sculpting loop • striations','Strength',.394)
    setting(5,'Scored clay','Strength',.31)
    # Larger compressed thumb pads interrupt the side planes of the rolls.
    g=Surface(5)
    g.norm=g.b.inputs['Normal'].links[0].from_socket
    pad=g.noise('Compressed patches',125,1.4,dist=.29)
    g.bump('Pressure marks',pad,.0019,.44)
    g.finish()
    g=Graph(mat(8))
    g.input('Roughness',.071)
    g.input('Base Color','222121')
    # Slightly softer reflectance away from direct key, retain crisp metal inlays.
    g=Graph(mat(9))
    g.input('Metallic',.68)
    g=Surface(14)
    g.tint(rgb('ede5dc'),1,'Unbleached | softer whites')
    g.finish()

if __name__=='__main__':
    assert Path(bpy.data.filepath).stem=='12_premium_clay'
    area('Key | softbox',(.74,-1.23,1.62),(0,0,.76),57,1.02,(1.,.865,.755),1.14,False)
    area('Fill | bounce',(-.65,-1.39,1.07),(0,0,.67),21,1.48,(.89,.91,1.),show=False)
    area('Rim | softbox',(-.62,.48,1.28),(0,0,.89),25,.32,(.169,.448,1.),.76)
    area('Return | low bounce',(.45,-.87,.18),(0,0,.4),4.5,.96,(1.,.934,.83),show=False)
    area('Crown | silk',(.41,.44,1.55),(0,.01,.92),11,.64,(1.,.865,.77),.31)
    area('Edge | blue gauze',(-.32,.26,1.21),(0,0,.96),7.6,.24,(.18,.46,1.),.1)
    area('Ear | bounce',(-.46,-.18,.77),(-.06,.0,.81),.94,.24,(1.,.57,.37),show=False)
    area('Pearl | catch',(.35,-1.,1.65),(0,-.1,.86),2.4,.31,(1.,.94,.82),.15)
    # Bring the crest down to the original one-metre datum; leave the face untouched.
    for o in sc.objects:
        if 'lock_id' in o:
            q=pts(o)
            if q[:,2].min()<52:
                d=np.zeros_like(q)
                d[:,2]=3.4613*smooth((52-q[:,2])/26)
                delta_key(o,'Crest | scale datum',d)
    g=Graph(mat(7))
    g.input('Coat Weight',.13)
    g.input('Coat Roughness',.27)
    g.input('Specular IOR Level',.34)
    finish_portrait()
    environment()
    portrait()
    sc.camera=bpy.data.objects['Test | E']
    sc.render.resolution_x=608;sc.render.resolution_y=760;sc.cycles.samples=10
    sc['Guide']='13 • Sage. Camera E: 85 mm vertical 4:5; A: 9:10; D: 1:2. Rest face.'
    save('light_'+tag,True)
    preview('bust head45 profile',d=555,s=6)
    shot('A',540,600,9)
    smile().value=.64
    shot('E',544,680,11)
    preview('front right back',h=768,s=5)
