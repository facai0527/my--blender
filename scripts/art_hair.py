"""Pass 10. A cut made of sweeping rolls, counter-curls and a handful of pinched tips."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
import clay as c
from math import sin,cos,pi
from mathutils import Vector as V

assert Path(bpy.data.filepath).stem=='09_material_preview'
c.root=bpy.data.objects['ME | 1 m • sole origin']
c.mat=bpy.data.materials['05 Hair • espresso']
for ob in list(sc.objects):
    if 'lock_id' in ob:bpy.data.objects.remove(ob,do_unlink=True)

count=0
def roll(name,guide,flat=.81,twist=.45,groove=.17):
    global count
    count+=1
    if name in ('Fringe | S','Fringe | comma','Fringe | long right','Fringe | left tumble','Fringe | crown hook','Fringe | overlap','Fringe | picked edge'):
        guide=[(x,y-(5 if 'overlap' in name or 'picked' in name else 1),t,w*.86) for x,y,t,w in guide]
        groove=.24
    if name in ('Fringe | curtain','Fringe | recess','Fringe | split'):
        guide=[(x+(-3 if x<0 else 2),y+2,t-5,w*.78) for x,y,t,w in guide]
    if name.startswith('High wave'):
        guide=[(x,y,t,r*.88) for x,y,t,r in guide]
    if name.startswith('Flick'):
        guide=[(x,y,t,r*.73) for x,y,t,r in guide]
    if name=='Fringe | overlap':
        guide=[(x+3,y-3,t-1,r*.86) for x,y,t,r in guide]
    if name=='Fringe | broken hook':
        guide=[(x+4,y,t+3,r*1.27) for x,y,t,r in guide]
    if name=='Fringe | crown hook':
        guide=[(x-3*c.ease((t-68)/19),y-4,t-2,r*1.05) for x,y,t,r in guide]
    if name.startswith('Deep sweep'):
        guide=[(x,y,t,r*1.045) for x,y,t,r in guide]
    if name=='Crest | counter curl':
        guide=[(x-3,y,t+11*c.ease((t-80)/38),w*.8) for x,y,t,w in guide]
    if name=='Crest | cheekward':
        guide=[(x-3,y,t-2,w*.84) for x,y,t,w in guide]
    if name=='Fringe | brush':
        guide=[(x,y,t+2,w*.68) for x,y,t,w in guide]
    if name=='Top | bent thread':
        guide=[(x-3*c.ease((44-t)/15),y,t,r*1.18) for x,y,t,r in guide]
    # Blend a rotating tool frame with parallel transport around the inside of hooks.
    seq=c.rows(guide,5)
    p=[V(q[:3]) for q in seq]
    phase=count*2.39
    arc=np.cumsum([0]+[(a-b).length for a,b in zip(p,p[1:])])
    rings=[];uv=[];lat=None
    for j,P in enumerate(p):
        f=arc[j]/arc[-1]
        r=seq[j][3]
        T=(p[min(j+2,len(p)-1)]-p[max(0,j-2)]).normalized()
        N=(P-V((0,773,129))).normalized()
        U=T.cross(N).normalized()
        if lat is not None:
            trans=(lat-T*lat.dot(T)).normalized()
            U=trans.lerp(U,.105 if trans.dot(U)>0 else 0).normalized()
        lat=U
        B=U.cross(T).normalized()
        a=twist*(f-.36)+.25*sin(phase+4.8*f)
        w=U*cos(a)+B*sin(a)
        n=B*cos(a)-U*sin(a)
        ring=[]
        # The pinched ridge wanders across the crest. Outer edge is rolled rather
        # than bevelled; the thumb dent is local, not a continuous leaf vein.
        pinch=.36*sin(phase+3.4*f)+.12
        press=c.ga((f-.55-.18*cos(phase))/.19)
        for u in c.angles(32):
            s=sin(u); d=cos(u)
            l=s*(1+.065*sin(u*3+phase+4*f)+.05*sin(u+5*f))
            cut=(groove*c.ga((s-pinch)/.195)*(.35+.75*press)
                +.09*c.ga((s+.57-.15*cos(f*3+phase))/.15)+.16*press*c.ga((s-.26)/.48))
            h=(d-cut*max(0,d)**1.2)*flat*(1+.14*sin(phase+5*f))+.093*s*s
            ring.append(P+r*(l*w+h*n))
            uv.append((s*.012,d*.012,arc[j]/980))
        rings.append(ring)
    if name.startswith(('Undercut','Deep sweep','High wave','Flick')):
        for line in rings:
            for v in line:
                # Carve an arch clear of each helix.
                v.z-=23*c.ease((v.z-127)/42)*c.ga((v.y-785)/24)*c.ease((abs(v.x)-51)/17)
    for line in rings:
        for v in line:
            v.x*=1-.062*c.ease((abs(v.x)-61)/27)*c.ease((v.y-705)/42)
            v.y-=6*c.ease((v.y-826)/48)
    o=c.surface(name,rings,caps=True,pivot=guide[0])
    o['lock_id']=count
    attr(o,'Curl coordinates',uv)

c.group('03a | Hair • nape & crown')
# Occipital silhouette. Each guide is a zigzag in cylindrical coordinates:
# a soft root under the crown, a heavy arc, then a return towards the neck.
skull=[(36,15,22),(48,42,49),(67,65,77),(91,79,90),(122,84,95),
       (144,80,92),(169,71,83),(190,57,71),(209,40,56),(226,23,37)]
def fall(label,a,yaw,z,r,depth,thick=.8):
    line=[]
    for k,(ang,t,R,h) in enumerate(zip(yaw,z,r,depth)):
        b=math.radians(a+ang)
        w,d=c.interp(skull,t)
        line.append(((w+h)*sin(b),774+(d+h)*cos(b)-7*c.ease((t-190)/32),t,R))
    roll(label,line,thick,.95*sin(a+.3))
for i,(a,w,T,h,v) in enumerate([
 (-82,16,169,14,-1),(-66,19,194,22,1),(-49,17,202,12,-1),(-31,22,217,25,1),
 (-15,15,224,14,1),(5,23,226,19,-1),(23,18,223,7,-1),(39,20,210,23,1),
 (58,17,198,10,-1),(75,19,183,16,1),(88,14,154,15,1)]):
    fall('Undercut | %02d'%i,a,[h,h*.6,0,-v*8,v*5],[T-85,T-62,T-36,T-11,T],
         [6,w,w*.93,w*.62,2.9],[-12,-6,-2,1,1],.77)
for i,(a,w,T,start,h,v) in enumerate([
 (-99,15,140,59,23,1),(-87,20,148,68,-16,-1),(-70,19,171,57,-22,-1),
 (-54,22,187,72,-17,1),(-39,14,166,84,-13,1),(-26,24,207,76,-23,1),
 (-9,20,192,82,-24,-1),(8,23,211,91,-31,1),(24,19,184,61,-22,1),
 (42,24,191,71,-31,-1),(57,16,151,55,-20,-1),(73,22,168,60,-23,-1),
 (86,19,145,67,-5,1),(99,14,140,76,-12,-1)]):
    H=T-start
    fall('Deep sweep | %02d'%i,a,[h,h*.49,0,8*v,1,9*v],
         [start,start+.24*H,start+.51*H,T-23,T-9,T],
         [6,w*.81,w,w*.67,w*.42,1.9+i%3],[-14,-4,-1,2,4,3],.71)
for i,(a,b,w,T,v) in enumerate([
 (-105,43,18,110,1),(-89,25,14,87,1),(-72,29,23,136,-1),(-48,17,20,114,1),
 (-31,31,16,141,-1),(-18,16,24,123,1),(1,-12,18,151,1),(19,-29,23,119,-1),
 (35,-41,16,133,-1),(52,-33,22,147,-1),(65,-27,15,102,-1),(85,-24,21,129,1),
 (100,-36,14,99,1)]):
    fall('High wave | %02d'%i,a,[b,b*.67,0,-b*.21,v*7,v*13],
         [47,44+i%3*4,62,62+.42*(T-62),T-9,T],
         [5,w*.84,w,w*.72,w*.45,2.3],[-19,-4,0,4,7,6],.74)
for j,(a,h,t) in enumerate([(-73,-23,144),(-49,-21,165),(-12,18,175),(34,-21,151),(70,-29,129),(92,-20,112)]):
    fall('Flick | %02d'%j,a,[h,h*.56,0,5,3],[t-57,t-34,t-15,t-3,t],[4,11,8,4,1.6],[-6,8,13,15,18])
for j,x in enumerate([-28,-7,12,32]):
    roll('Neck | tuck %d'%j,[(x,804,167,6),(x,811,191,17),(x-3,801,213-abs(x)*.22,13),(x*.77,795,227-abs(x)*.32,3)])

c.group('03b | Hair • swept fringe')
for s in [-1,1]:
    roll('Temple | velvet',[(s*54,751,99,5),(s*66,756,127,15),(s*61,755,148,10),(s*58,756,171+s*3,4),(s*57,754,176+s*3,1.6)],.65)
    roll('Temple | return',[(s*47,725,67,6),(s*70,727,88,16),(s*71,732,113,18),(s*65,736,130,11),(s*67,751,148,2.6)],.83,-s*.63)
    roll('Temple | under',[(s*35,719,67,8),(s*51,703,85,17),(s*55,704,108,13),(s*60,711,123,8),(s*57,719,137,2)],.77,s*.48)

def paint(lines):
    for name,depth,turn,pts in lines:roll(name,pts,depth,turn)
paint([
('Left | broad arc',.81,-.62,[(-4,756,55,8),(-32,732,50,18),(-58,723,69,21),(-76,729,88,16),(-80,733,113,11),(-76,739,133,3.5)]),
('Left | flip',.83,-1.2,[(-50,739,61,6),(-70,738,77,14),(-80,749,98,15),(-92,749,111,7),(-96,747,124,1.8)]),
('Left | vanishing',.69,.8,[(-53,755,59,7),(-78,763,75,13),(-89,769,97,10),(-93,777,106,6),(-98,782,104,1.8)]),
('Right | wave',.8,.78,[(24,747,48,8),(50,725,58,22),(71,725,82,20),(79,743,105,14),(86,750,120,10),(93,750,121,2.8)]),
('Right | high curl',.72,-.74,[(17,759,57,6),(44,743,43,15),(66,745,56,16),(80,750,72,11),(87,754,81,5),(90,752,90,2.3)]),
('Right | back bend',.74,.8,[(60,757,78,8),(76,757,99,17),(81,750,120,12),(79,756,139,7),(73,759,149,2.2)]),
('Right | crest',.7,.7,[(43,742,62,5),(62,721,72,11),(80,726,90,10),(92,733,96,5),(96,737,102,1.4)]),
('Top | backcomb',.85,-.9,[(-32,786,64,7),(-11,777,44,17),(14,781,40,20),(35,792,51,15),(49,804,65,8),(53,815,75,2.8)]),
('Top | ripple',.85,-.3,[(-43,769,64,7),(-36,754,47,14),(-16,751,35,14),(4,750,36,9),(20,755,43,3)]),
('Top | high spring',.8,-.7,[(32,771,61,7),(24,747,42,14),(19,736,31,12),(7,730,26,7),(-4,729,28,2.8)]),
('Top | bent thread',.86,.26,[(29,756,59,5),(37,742,45,8),(37,737,35,5),(31,731,24,1.5)]),
('Top | thrown left',.82,-.6,[(21,739,57,7),(-8,715,42,15),(-32,710,44,14),(-55,709,55,11),(-72,711,57,8),(-82,711,53,4),(-85,712,48,1.5)]),
('Top | undercut',.85,.4,[(2,749,45,6),(-11,736,32,9),(-31,733,30,8),(-44,737,37,4),(-48,740,43,2)]),
('Temple | accent',.82,-.76,[(-65,747,80,6),(-83,752,94,10),(-93,751,107,6.5),(-100,749,123,4),(-97,745,132,1.2)]),
('Temple | accent right',.74,.72,[(56,736,69,5),(77,730,76,9),(89,729,93,7),(94,732,110,3.7),(100,730,114,1.4)]),
('Right | split tip',.79,.82,[(43,745,68,7),(57,741,49,9),(70,740,51,6),(80,742,60,2)]),
('Top | counter stroke',.88,.95,[(-9,742,45,4),(-33,737,42,10),(-50,741,51,8),(-63,743,52,4),(-69,746,49,1.8)]),
('Fringe | recess',.8,.26,[(-20,720,72,7),(-18,698,87,16),(-20,692,103,10),(-19,690,119,3)]),
('Fringe | curtain',.82,-.8,[(25,719,64,9),(17,696,81,19),(15,688,102,14),(7,685,116,8),(4,684,126,1.7)]),
('Fringe | split',.74,.6,[(35,716,62,8),(46,696,78,15),(38,691,96,12),(30,691,108,8),(24,690,114,1.8)]),
('Fringe | left tumble',.84,-1.04,[(-9,724,48,8),(-32,703,62,18),(-55,698,80,17),(-64,700,100,13),(-65,707,114,9),(-60,711,126,2.4)]),
('Fringe | temple flick',.88,-.7,[(-35,714,61,6),(-57,708,75,11),(-70,712,89,11),(-77,713,104,5),(-82,719,111,1.5)]),
('Fringe | comma',.79,1.08,[(11,710,54,9),(-11,695,64,19),(-32,688,82,16),(-36,685,99,11),(-36,686,116,8),(-44,690,128,2.1)]),
('Fringe | under curl',.7,.43,[(-8,708,61,7),(-24,690,81,13),(-29,687,95,10),(-25,687,108,3.6)]),
('Fringe | S',.88,-.88,[(22,711,61,6),(8,693,76,16),(-2,682,91,17),(-4,681,110,12),(-11,679,126,7),(-21,677,133,1.6)]),
('Fringe | overlap',.76,-.84,[(21,702,74,8),(16,685,91,10),(11,680,108,8),(5,679,114,4),(-3,676,119,1.45)]),
('Fringe | long right',.91,.87,[(6,736,54,6),(25,709,55,17),(39,688,68,17),(47,687,89,13),(53,691,105,9),(50,695,118,2.5)]),
('Fringe | outward crest',.79,.74,[(12,734,56,6),(31,715,53,13),(54,704,66,14),(64,707,84,10),(67,711,101,5),(72,716,107,1.8)]),
('Fringe | left lift',.82,.59,[(10,725,47,6),(-11,709,47,12),(-31,700,57,11),(-47,695,73,8),(-51,693,87,1.8)]),
('Fringe | crown hook',.94,-1.2,[(-23,725,52,6),(-5,707,43,13),(11,694,50,16),(15,684,65,14),(8,678,79,10),(-4,676,86,5.5),(-11,677,86,2.2)]),
('Fringe | picked edge',.77,.86,[(-28,699,69,5),(-41,691,80,7),(-49,688,96,5),(-48,686,108,1.7)]),
('Fringe | flying curl',.81,.68,[(44,700,83,4),(50,692,98,8),(59,694,108,6),(66,696,113,3.7),(68,702,122,1.8)]),
('Fringe | broken hook',.75,.85,[(13,688,88,5),(15,681,103,6),(10,679,117,4),(2,676,125,1.4)]),
('Fringe | brush',.93,-.5,[(-19,695,79,6),(-23,685,93,9),(-22,681,104,6),(-17,680,114,2)]),
('Crest | left chisel',.79,-.96,[(-47,724,64,6),(-61,713,73,9),(-76,710,88,6),(-87,716,92,4),(-92,720,97,1.7)]),
('Crest | side curl',.85,.79,[(-62,734,86,6),(-81,729,106,11),(-86,728,124,7),(-92,736,134,2)]),
('Crest | counter curl',.87,-.64,[(63,740,81,5),(80,737,92,9),(87,736,110,8),(97,741,120,5),(104,742,119,1.5)]),
('Crest | soft split',.73,-.4,[(25,733,53,4),(41,723,42,9),(57,721,45,8),(72,721,55,4),(78,728,64,1.6)]),
('Crest | crown turn',.86,.25,[(-12,725,46,5),(-23,716,38,9),(-39,712,40,7),(-51,714,50,4),(-60,714,53,1.7)]),
('Crest | cheekward',.76,.55,[(38,706,80,6),(40,692,94,8),(39,686,106,5),(32,684,114,2.2)]),
('Crest | glint',.69,.77,[(-3,692,77,4),(-10,682,93,7),(-10,676,110,4),(-15,676,120,1.6)]),
])
bpy.context.view_layer.update()
camera('reverse',150,0,770,145,280,10)
camera('opposite',-82,0,772,150,280)
save('hair_'+tag,True)
preview('bust head45 profile reverse opposite',d=522,s=4)
