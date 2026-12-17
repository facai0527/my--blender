"""Retain the 05 topology. Add local blendshapes and a post-Mirror cloth correction."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
assert Path(bpy.data.filepath).name=='06_source_05.blend'

def features(o):
    p=pts(o)
    x,y,t=p.T
    f=smooth((750-y)/25)
    d=np.zeros_like(p)
    # Soften the original two alar depressions while retaining the undercut.
    a=G((x-9.3)/3.6)*G((t-187.75+.29*(x-9.3))/1.43)
    nose=-3.8*a-1.7*G((x-17.6)/2.6)*G((t-183)/5.5)
    nose+=1.7*G((x-10)/4.6)*G((t-187.8+.18*(x-9.3))/2.5)
    nose-=2.6*G(x/10.6)*G((t-181.7)/8.6)
    nose+=1.2*G((x-12.4)/4.2)*G((t-181)/5.8)
    d[:,1]=nose*f
    d[:,0]=f*.85*(x/10)*G(x/15)*G((t-181)/10)
    d[:,2]=f*.79*G(x/10.8)*G((t-183)/7.6)
    # Sculpt the vermilion on the continuous facial skin.
    c=210-.0023*x*x-.32*G((x-9)/6)
    l=smooth((24.6-x)/10.6)
    u=G((t-c+3.2+1.08*G((x-6)/5))/3.9)
    v=G((t-c-4.1)/4.45)
    d[:,1]-=f*(l*((1.07+.36*G((x-6)/4))*u+1.48*v+.91*G((t-c)/1.3))+.39*G((x-19)/4)*G((t-c)/4))
    d[:,2]+=f*(-1.01*G((x-21.5)/6.5)*G((t-209)/6)+l*(.49*v-.36*u))
    # Cheek fullness and softer taper into the chin, preserving chin height.
    d[:,0]+=1.45*G((x-35)/17)*G((t-215)/19)*smooth(x/17)*smooth((796-y)/38)
    d[:,1]-=(1.5*G((x-36)/16)*G((t-192)/15)+.85*G(x/23)*G((t-231)/10))*f
    # Diffuse only the high curvature changes. Keep the smile line and symmetry seam.
    q=p+d
    ei=np.empty(len(o.data.edges)*2,np.int32)
    o.data.edges.foreach_get('vertices',ei)
    ei=ei.reshape(-1,2)
    i,j=np.concatenate((ei,ei[:,::-1])).T
    w=np.bincount(i,minlength=len(p)).clip(1)
    m=.41*G((t-182)/10)*G(x/22)*f+.57*G((t-234)/9)*smooth((789-y)/46)
    m+=.28*G((t-212)/16)*G((x-42)/13)
    for _ in range(5):
        avg=np.column_stack([np.bincount(i,weights=q[j,k],minlength=len(p))/w for k in range(3)])
        q+=(avg-q)*m[:,None]
        q[x<.0001,0]=0
    delta_key(o,'06 | Soft alae, lip bow and jaw',q-p)

def curl(o):
    # Ring-based deformation of the original sculpted locks, not replacement geometry.
    k=o['lock_id']
    if o.name=='Crown stroke | 14':return
    p=pts(o).reshape(-1,20,3)
    c=p.mean(1)
    w=p-c[:,None,:]
    n=np.gradient(c,axis=0)
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.001)
    v=np.linspace(0,1,len(p))
    t=v[:,None,None]
    s=math.sin(k*27.14)
    a=math.sin(k*9.38)
    b=math.cos(k*3.1)
    normal=(c-[0,774,132])
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],.01)
    side=np.cross(n,normal)
    strength=.65 if o.name.startswith(('Crown','Temple')) else 1
    bow=strength*(np.sin(np.pi*v)*4*s+np.sin(2*np.pi*v)*2.2*b+v**3*3*a)
    off=bow[:,None]*side+((1.6*b*np.sin(np.pi*v))[:,None]*normal)+(v**2*4.0*s*strength)[:,None]*n
    theta=.62*(s*t+.56*b*np.sin(4*t))
    twist=w*np.cos(theta)+np.cross(n[:,None,:],w)*np.sin(theta)
    variable=(1+.108*a*np.sin(t*np.pi)+.13*s*np.sin(2*t*np.pi)+(.19+.15*b)*t**4)
    d=twist*variable-w+off[:,None,:]
    d*=smooth((p[:,:,2]-24)/14)[:,:,None]
    delta_key(o,'06 | Curl tension',d.reshape(-1,3))

def cloth_group():
    g=bpy.data.node_groups.new('06 | Cloth • left and right tension','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    amp=g.interface.new_socket(name='Amount',in_out='INPUT',socket_type='NodeSocketFloat')
    amp.default_value=1.0; amp.min_value=0; amp.max_value=1.35
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(typ,x,y):
        a=g.nodes.new(typ); a.location=(x,y);return a
    link=g.links.new
    inp=node('NodeGroupInput',-580,370)
    pos=node('GeometryNodeInputPosition',-750,0)
    split=node('ShaderNodeSeparateXYZ',-560,0)
    link(pos.outputs[0],split.inputs[0])
    gt=node('ShaderNodeMath',-370,0)
    gt.operation='GREATER_THAN'
    link(split.outputs[0],gt.inputs[0])
    gt.label='Mirror plane in object space'
    sw=node('GeometryNodeSwitch',55,0);sw.input_type='VECTOR'
    link(gt.outputs[0],sw.inputs['Switch'])
    for idx,side in enumerate(['L','R']):
        a=node('GeometryNodeInputNamedAttribute',-190,-195-idx*170)
        a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value='Press_'+side
        link(a.outputs['Attribute'],sw.inputs[idx+1])
    mul=node('ShaderNodeVectorMath',260,0);mul.operation='SCALE'
    link(sw.outputs[0],mul.inputs[0]);link(inp.outputs[1],mul.inputs['Scale'])
    edit=node('GeometryNodeSetPosition',470,370)
    link(inp.outputs[0],edit.inputs[0]);link(mul.outputs[0],edit.inputs['Offset'])
    link(edit.outputs[0],node('NodeGroupOutput',700,370).inputs[0])
    return g,gt.name

def fold(o,jeans):
    x,y,z=pts(o).T
    for label,h in [('L',-1),('R',1)]:
        if jeans:
            u=np.clip((x-61)/44,-1,1);v=np.clip((764-y)/55,-1,1)
            q=(z-753-h*9+u*(17 if h>0 else -11)+v*7)/13
            r=(z-843+h*10-u*(17 if h<0 else -6)-v*7)/16
            k=(z-887-h*4+u*(15 if h>0 else -14))/8
            pressure=(-3.6*G(q)+2.1*G(q-1.27))*(.48+.54*v+.24*h*u)
            pressure+=(-3.2*G(r)+2.7*G(r+1.4))*(.63-.35*h*v)
            pressure+=(-3.8*G(k)+2.1*G(k-1.3))*(.67+.29*u)
            dz=(h*(7*v+5*u)*G((z-790)/74)+h*5*(v-.42*u)*G((z-877)/39))
            weight=smooth((z-667)/30)*smooth((922-z)/22)
        else:
            u=np.clip((x-(.36*z-17))/32,-1,1)
            v=np.clip((767-y)/40,-1,1)
            q=(z-491+u*h*18+v*11-h*11)/10
            r=(z-522-u*h*14+v*6)/8
            pressure=(-3.4*G(q)+2.1*G(q-1.31))*(.63+.36*v)
            pressure+=(-2.8*G(r)+1.64*G(r+1.1))*(.66+.34*u)
            dz=h*5.3*(u+.48*v)*G((z-451)/57)+h*4*v*G((z-507)/24)
            weight=smooth((z-389)/35)*smooth((550-z)/26)
        move=np.column_stack([h*u*pressure,-v*pressure,-dz])*weight[:,None]/980
        attr(o,'Press_'+label,move)
    m=o.modifiers.new('06 | Asymmetric fold tension','NODES')
    m.node_group=gn.copy()
    m.node_group.name='Press | '+o.name
    m.node_group.nodes[centre].inputs[1].default_value=-o.matrix_world.translation.x
    o.modifiers.move(len(o.modifiers)-1,1)

gn,centre=cloth_group()
for o in list(sc.objects):
    if o.name.startswith('Anatomy |'):features(o)
    if 'lock_id' in o:curl(o)
    if o.name.startswith(('Sleeve |','Jeans | continuous','Jeans | outseam','Jeans | seam cord')):
        fold(o,o.name.startswith('Jeans'))
bpy.data.node_groups.remove(gn)
setup()
save('06_refined_model' if tag=='60' else '06_refined_'+tag,tag!='60')
preview('face profile right45 front right back fold',h=864,d=620,s=5)
