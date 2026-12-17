"""Pass 11 • continuous facial planes, expression, ear folds and re-cut acetate."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from art_forms import *
from palette import mat
assert Path(bpy.data.filepath).stem=='10_artistic_hair'
o=find('Anatomy')
p=mixed(o)
x,y,t=p.T
f=smooth((743-y)/31)
def spot(a,b,w,h):return G((x-a)/w)*G((t-b)/h)
def pair(a,w):return G((x-a)/w)+G((x+a)/w)
# Broad transition into the orbital mask; preserve the eyelid rim.
dy=-1.92*spot(26,131,21,8)+1.04*spot(35,145,13,6)-1.4*spot(10,140,11,10)
dy+=.9*spot(47,156,11,14)-.78*spot(38,174,14,7)
# The tip, the two alar pads, columella and recesses share the same surface.
bridge=10.3*G(x/9.5)*G((t-165)/18.4)
bulb=16.85*np.exp(-((x/12.9)**2+((t-181.0)/11.25)**2)**1.23)
wings=8.8*pair(12.65,5.1)*G((t-183.15)/6.24)
rim=1.27*pair(17.8,2.55)*G((t-183.8)/6.41)
nares=pair(9.25,3.75)*G((t-187.4+.25*(x-9.25))/1.79)
septum=3.27*G(x/5.15)*G((t-188)/4.11)
front=695.74-.13*(t-181)+.009*x*x-bridge-bulb-wings+rim+4.96*nares-septum
w=smooth((24-x)/7)*smooth((t-141)/18)*smooth((198-t)/7)
dy=dy*(1-w)+(front-y)*w
dy+=.9*spot(0,194,8,2.8)-.82*pair(3.6,2.5)*G((t-198)/4.2)+.49*spot(0,198,2.5,4.6)
# Pull the mouth back into its supporting planes. One lip rolls over the other.
c=209.85-.0023*x*x-.32*G((x-9)/6)-1.01*G((x-21.5)/6.5)
lip=G((x/19)**2)
dy+=lip*(1.63*G((t-205.5)/4.57)+1.28*G((t-214.2)/5.21))
dy-=.93*spot(16,207,6,4.35)+.67*spot(13,213,8,3.2)
dy-=.46*spot(22.6,208,3.9,3.15)+.35*spot(25,212,6.3,3.9)
dy+=.63*G((x-21-.49*(t-200))/3.7)*G((t-201)/7.6)
dy-=1.8*spot(33,190,15,13)+1.23*spot(38,205,18,17)
dy+=.74*spot(25,219,11,8)-1.29*spot(13,231,14,10)
dt=1.9*spot(0,183,9.28,6.6)+.62*spot(13.3,183,5.6,4.6)-.37*nares
dt+=.72*spot(21.5,208,7,6)-.4*spot(6,205,4.9,3.45)-.55*spot(0,215,13,4.7)
dx=x*(.048*spot(0,184,18,9)+.035*spot(0,209,27,9))*f
dx+=smooth((792-y)/48)*smooth(x/15)*(.7*spot(39,221,22,18)+1.28*spot(19,237,14,10))
delta_key(o,'11 | Alar planes • bow • masseter',np.column_stack((dx,dy*f,dt*f)))
attr(o,'Alar warmth',f*nares*.735)
attr(o,'Blush',f*(.57*spot(38,189,18,15)+.67*spot(0,183,17,13)+.17*spot(22,207,11,9))+.14*G((t-617)/32)*smooth((x-140)/20))
def hand(h,x,y,t):
    a=smooth(x/13)*smooth((760-y)/33)
    return ((.7*spot(0,180,20,13)-.68*spot(0,212,29,11)+.56*spot(0,233,32,12))*f,
        h*a*(.69*spot(34,188,18,18)-.58*spot(21,208,8,5)+.53*spot(11,179,8,9)),
        h*a*(-1.12*spot(25,130,27,10)+.67*spot(15,185,6,9)-.82*spot(21,209,10,7)+.94*spot(27,228,15,11)))
lateral(o,'11 • Hand pressure',hand)
corner=spot(22,208,11.2,10.8)
cheek=spot(32,192,14,14)
dx=(3.62*corner+.85*cheek+1.15*spot(10,210,12,8))*smooth(x/13)
dy=1.69*corner-2.68*cheek-.65*spot(26,211,6.5,4.3)+.53*spot(24,199,4,9)
dt=-3.64*corner-3.35*cheek-.65*spot(6,205,9,5)+.47*spot(0,215,13,6)-.9*spot(34,164,16,6)
delta_key(o,'Smile | cheek + corner',np.column_stack((dx,dy,dt))*f[:,None])
smile().value=0
o.active_shape_key_index=len(o.data.shape_keys.key_blocks)-1
o['Expression guide']='Smile | cheek + corner: 0 = rest, 0.6 = soft, 1 = full. No driver.'

o=find('Brow')
def brow(h,x,y,t):
    b=G((x-24)/16)
    return (h*(2.35*G((x-10)/7)-.4*b),-1.54*b-.76*G((x-10)/10),
        -h*(2.14*b+.49)-1.43*G((x-35)/10)+1.6*G((x-47)/5)+.48*np.sin(x*.57+h*.8))
lateral(o,'11 • Attitude',brow)
o=find('Ear | helix')
x,y,t=pts(o).T
u=(x-67.5)*.74+(y-781)*.673+.21*(t-178)
r=np.arange(len(x))//48
h=smooth((r-4)/4)
d=h*(3.7*G((u-5+.23*(t-178))/4)*G((t-176)/10)+2.7*G((u+2)/6)*G((t-169-.46*u)/3)
    -3.18*G((u+4)/6)*G((t-180)/6)+1.28*G((t-192)/5))
delta_key(o,'11 | Folded antihelix',np.column_stack((d*.673,-d*.74,h*1.5*G((t-185)/6))))
lateral(o,'11 • Ear cant',lambda s,x,y,t:(s*.06*(t-174),s*.48*G((t-177)/18),s*1.28*smooth((x-54)/22)))
attr(o,'Ear flush',.65*G((t-178)/14)*G((u+3)/13)*h)

for o in bpy.data.collections['03c | Sunglasses • hide this collection'].objects:
    if o.type!='MESH':continue
    x,y,t=pts(o).T
    name=o.name
    dx=np.zeros_like(x);dy=dx.copy();dt=dx.copy()
    if 'rim' in name or 'lens' in name:
        dt+=.83*G((x-13)/17)-.57*G((x-50)/12)+.031*(t-159)
        dy+=-.79*G((x-44)/16)+.36*G((x-14)/10)
        if 'rim' in name:
            band=np.arange(len(x))//52
            outside=np.array([1,.87,.43,.12,0,0,0,.06,.91,1])[band]
            dt+=outside*(-.95*G((t-140)/9)+.37*G((t-178)/7))
            dx+=outside*(1.75*G((x-61)/8)-.69*G((x-7)/6))
            dy+=np.array([.7,.41,.1,0,.2,.42,.43,.38,-.1,-.32])[band]
            o.modifiers[1].render_levels=2
        else:
            # Rectangular contours on a single optical dome. A homothetic
            # loft would create four facets and split a softbox into wedges.
            back=np.arange(len(x))//52>=5
            dy=686.5+.00278*x*x+.13*(t-141)-.48+.0057*(x-33)**2+.0077*(t-159)**2+2.19*back-y
            o.modifiers[1].render_levels=2
    if 'temple' in name:
        dx-=2.65*smooth((y-738)/36)
        dt+=1.52*G((y-754)/21)-1.35*G((y-779)/13)
    if 'hinge' in name:
        dx-=1.16
        dt-=.29*(t-146)
        if 'rivet' not in name:o.data.materials[0]=mat(7)
    if 'front rivet' in name:
        dt+=-1.4-.22*(t-146)
        dy-=.91
    if 'bridge' in name:
        dt+=.81+.33*G(x/6)
    if 'brow lug' in name:
        dt-=.8
    delta_key(o,'11 | Hand cut acetate',np.column_stack((dx,dy,dt)))

save('face_'+tag,True)
preview('bust face head45 profile mouth',d=545,s=5)
camera('smile',0,0,770,153,292)
smile().value=1
preview('smile',d=545,s=5)
