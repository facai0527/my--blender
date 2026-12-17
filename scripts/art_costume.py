"""14 • shared fitting functions for adjoining pattern pieces, welts and hardware."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from art_light import *
from art_forms import lateral

def ridge(k):
    return -.92*G(k)+.72*G(k+1.41)+.23*G(k-1.6)
def arms(h,x,y,t):
    u=np.clip((x-(.373*t-21))/33,-1,1)
    v=np.clip((780-y)/37,-1,1)
    # Tight inside and long, stretched outer elbow, easing towards the wrist.
    q=(t-439+h*7+u*(14+h*9)-9*v)/11
    p=3.51*ridge(q)*(.56-.33*u+.22*v)
    p+=2.7*ridge((t-469+12*v-18*u-h*10)/14)*(.58+.32*u)
    p+=2.9*ridge((t-512+4*v+u*19+h*4)/9)*(.64+.31*v)
    p*=smooth((t-393)/20)*smooth((537-t)/17)
    return h*p*u,-p*v,(9*h*v+6*u)*G((t-447)/51)+3.8*h*v*G((t-542)/28)
def pants(h,x,y,t):
    u=np.clip((x-(59+.058*(t-750)))/43,-1,1)
    v=np.clip((768-y)/51,-1,1)
    # Ease the shin, brace at the knee, turn the hem over the shoe tongue.
    p=2.6*ridge((t-771-u*(12+h*10)+h*12+10*v)/17)*(.72-.37*v)
    p+=3.5*ridge((t-852+24*h*u-9*v+11*h)/14)*(.68+.36*u)
    p+=4.3*ridge((t-905+u*13+v*8+h*6)/9)*(.73+.35*v)
    p+=2.45*G((t-914)/18)
    w=smooth((t-631)/60)
    dz=(8.4*h*u-5*v)*G((t-754)/60)+h*(10*u-5*v)*G((t-855)/55)
    dz+=(3.25*h*u+1.65*v-1)*smooth((t-878)/35)
    return h*(u*p+h*2.4*G((t-810)/88))*w,(-p*v+2.45*G((t-818)/55)-5*G((t-928)/26)*np.maximum(v,0))*w,dz*w
def tailoring(h,x,y,t):
    front=smooth((773-y)/57)
    k=smooth(x/32)
    shoulder=G((x-104)/32)*G((t-324)/44)
    flutter=G((x-46)/18)*G((t-320)/26)*front
    leaf=G((x-74)/23)*G((t-297)/18)*front
    lower=G((t-539)/43)
    tension=G((t-420)/75)*front
    side=G((x-85)/18)
    dx=h*k*(1.84*shoulder+(2*h-1)*flutter+1.46*leaf)
    dx+=h*k*(2.55*h*G((x-34)/16)*G((t-394)/76)*front-1.5*lower)
    dy=front*(-3.5*G((t-286)/16)*G((x-56)/22)+2.3*h*G((t-304)/11)*G((x-59)/18))
    dy+=(-1.94+h*1.45)*flutter+(1.9*h-1.35)*leaf
    dy-=tension*(2.3*G((x-53-.11*(t-389))/12)+1.53*h*G((x-32)/9))
    dy+=front*side*(2.37*ridge((t-450+(.5+h*.18)*(x-88)+8*h)/16)+1.97*ridge((t-509+.45*(x-86))/11))
    dy+=4.25*shoulder*np.clip((y-781)/29,-1,1)
    dz=(.89*h-1.72)*shoulder+(2.1*h-1.24)*flutter+(2.92*h-1.41)*leaf
    dz+=lower*(2.52*G((x-48)/29)+k*(3.26*h*G((x-77)/29)-2.74*side))
    dz+=h*1.38*tension*G((x-72)/25)
    return dx,dy,dz

def fit(o,fn):
    if o.modifiers[0].type=='MIRROR':
        lateral(o,'14 • Drape',fn)
    else:
        x,y,t=pts(o).T
        h=np.where(x>=0,1,-1)
        delta_key(o,'14 • Drape',np.column_stack(fn(h,np.abs(x),y,t)))

def fabric():
    for o in sc.objects:
        if o.type!='MESH':continue
        group=o.users_collection[0].name[:3]
        if group not in ('04a','04b','04c','04d','04e'):continue
        for mod in o.modifiers:
            if mod.type=='NODES' and mod.name.startswith('06'):
                for field in ('Press_L','Press_R'):
                    a=np.empty((len(o.data.vertices),3),np.float32)
                    o.data.attributes[field].data.foreach_get('vector',a.ravel())
                    attr(o,field,a*.67)
        if group=='04e':
            if o.name.startswith(('Jeans | continuous','Jeans | outseam','Jeans | seam cord','Jeans | rolled','Jeans | hem seam')):
                fit(o,pants)
            continue
        if group=='04d' and not o.name.startswith('Shoulder'):
            def full(h,x,y,t):
                a=arms(h,x,y,t);b=tailoring(h,x,y,t)
                return tuple(i+j*smooth((379-t)/34) for i,j in zip(a,b))
            fit(o,full)
        elif group=='04a':
            def jersey(h,x,y,t):
                k=smooth((755-y)/42)*smooth((50-x)/22)
                return .8*h*smooth(x/8)*k*G((t-314)/22),k*(1.28*ridge((t-383-h*x*.45)/22)-1.38*G((x-17)/7)*G((t-328)/31)),k*(2.1*G(x/15)+h*1.55*smooth(x/19))*G((t-303)/27)
            fit(o,jersey)
        else:fit(o,tailoring)
        if o.name.startswith(('Collar | folded','Collar | turned','Jacket | open','Sleeve | bent','Chest | shaped','Cuff | split')):
            solid=next(m for m in o.modifiers if m.type=='SOLIDIFY')
            vg=o.vertex_groups.new(name='Turn of cloth')
            x,y,t=pts(o).T
            a=.37+.48*G((t-286)/13)+.52*G((t-354)/21)+.42*G((t-526)/15)+.17*G((x-63)/16)
            for i,k in enumerate(a):vg.add([i],min(1.,k),'REPLACE')
            solid.vertex_group=vg.name
            solid.thickness_vertex_group=.72
            bevel=next(m for m in o.modifiers if m.type=='BEVEL')
            bevel.segments=4
            bevel.width*=1.17
    for i in (10,11,18,19,21):
        m=mat(i) if i!=21 else bpy.data.materials['21 Denim • collar binding']
        g=Graph(m)
        def N(label):return next(n for n in g.nodes if n.label==label)
        pants_dye=i in (11,19)
        cols=('536c84','627c94') if pants_dye else ('718fad','829fb7')
        for el,c in zip(N('Dye | shadow to washed').color_ramp.elements,cols):el.color=rgb(c)
        put(.244,N('Heather • pigment').inputs[0])
        put(.49,N('Soft yarn • pigment').inputs[0])
        put(.37,N('Bias variation • pigment').inputs[0])
        put(.16,N('Twill ribs').inputs['Strength'])
        put(.184,N('Nap').inputs['Strength'])
        put(2.21,N('Uneven yarn').inputs[1])
        # Fine directional nap in addition to the two twill axes.
        d=g.node('VectorMath','Slub | short staple')
        d.operation='MULTIPLY'
        put(N('Metric • character root').outputs['Object'],d.inputs[0])
        put((1.,1.,.35),d.inputs[1])
        fiber=g.node('TexNoise','Slub | soft fibres')
        put(d.outputs[0],fiber.inputs[0])
        put(1350.,fiber.inputs['Scale']);put(1.35,fiber.inputs['Detail'])
        shade=g.ramp('Cross-dye',fiber.outputs['Fac'],.24,.76,(.71,1.28))
        g.input('Base Color',g.mix('Thread | remnant dye',.45,g.b.inputs['Base Color'].links[0].from_socket,shade,'MULTIPLY'))
        g.input('Sheen Weight',.092)
        g.arrange()
    # Low bounce reaches the folds, flagged away from the bust.
    area('Floor | unbleached muslin',(.16,.7,.33),(0,0,.26),5.1,.74,(1.,.903,.762),.52,False)

if __name__=='__main__':
    assert Path(bpy.data.filepath).stem=='13_cinematic_lighting'
    fabric()
    save('fit_'+tag,True)
    preview('bust denim front right back fold shoes',h=840,d=520,s=6)
    smile().value=.64
    shot('E',480,600,9)
