from clay import *
import clay,random

def lock(name,pts,seed,flat=.74):
    """Sweep a thumb-pressed, fluted section along a changing scalp tangent."""
    curve=rows(pts,5)
    seq=[V(p[:3]) for p in curve]
    lines=[]
    last=None
    for j,(p,q) in enumerate(zip(seq,curve)):
        v=j/(len(seq)-1)
        tang=(seq[min(len(seq)-1,j+1)]-seq[max(0,j-1)]).normalized()
        normal=(p-V((0,775,130))).normalized()
        wide=tang.cross(normal).normalized()
        if last:
            if wide.dot(last)<0:wide=-wide
            wide=(last*.52+wide*.48)
            wide=(wide-tang*wide.dot(tang)).normalized()
        last=wide
        up=wide.cross(tang).normalized()
        twist=sin(seed*17)*(.80*v-.34)+.23*sin(seed+v*4)
        A=wide*cos(twist)+up*sin(twist)
        B=up*cos(twist)-wide*sin(twist)
        line=[]
        for u in angles(20):
            width=sin(u)
            depth=cos(u)
            radius=q[3]*(1+.04*sin(3*u+seed+v*4))
            channel=(.16*ga((width-.26*sin(seed+v*3))/.21)+.075*ga((width+.46)/.16))*max(0,depth)
            line.append(p+radius*(A*width+B*(flat*(depth-channel)+.1*width*width)))
        lines.append(line)
    ob=surface(name,lines,caps=True,pivot=pts[0])
    ob['lock_id']=seed

def cap():
    grid=[]
    for k in range(22):
        v=.018+.982*k/21
        line=[]
        for a in angles(72):
            bottom=92+46*ease((1-cos(a))/.9)+81*ease((-cos(a)+.04)/.74)
            z=mix(42,bottom,1-cos(pi*v*.5))
            w,d,mid=interp([(42,2,2,766),(47,34,42,766),(67,59,69,769),(98,73,83,774),
                    (126,76,88,775),(150,72,83,777),(178,63,74,777),(195,52,61,779),(220,26,31,777)],z)
            line.append((w*sin(a),mid-d*cos(a),z))
        grid.append(line)
    grid.insert(0,[(.5*sin(a),766-.5*cos(a),41.7) for a in angles(72)])
    grid.append([(min(48,abs(grid[-1][j][0])*.9)*sp(sin(a),0),774-38*cos(a),grid[-1][j][2]-8) for j,a in enumerate(angles(72))])
    grid.append([(20*sin(a),772-20*cos(a),126) for a in angles(72)])
    surface('Hair | interior mass',grid,caps=True,pivot=(0,775,110))

def curls():
    group('03a | Hair • nape & crown')
    cap()
    rng=random.Random(829)
    def rand(u=1):return rng.uniform(-u,u)
    # Radii on back of skull from nape to top; individual angular drift and bend.
    points=[(36,14,15),(47,43,53),(67,66,78),(90,79,91),(119,84,96),(143,81,92),
            (164,75,85),(186,61,74),(205,46,58),(218,31,46),(231,20,30)]
    seed=0
    for layer,(low,start,num,half,span,wid) in enumerate([(228,179,8,.97,12,12),(207,147,12,1.28,19,14),
          (183,116,15,1.38,19,14),(155,88,19,1.74,27,14),(129,66,19,1.91,22,15),
          (100,49,15,2.02,26,15),(77,39,12,2.01,19,15)]):
        for j in range(num):
            seed+=1
            u=(2*j/(num-1)-1)
            a=pi+half*u+rand(.058)
            yend=low-(u*u*span)+rand(7)
            ystart=start-u*u*span*.67+rand(5)
            curve=rand(.28)+.16
            bend=rand(.132)
            if layer==6:
                ystart+=12
                yend+=6
            wid0=wid+rand(2.4)
            d=rand(3)
            pts=[]
            for v,k,r in [(0,-19,.26),(.28,-6,.93),(.58,2,.94),(.86,4,.49),(1,4,.12)]:
                t=mix(ystart,yend,v)
                b=a+curve*(1-v)+bend*sin(v*pi)
                rx,ry=interp(points,t)
                pull=ease((t-186)/40)
                pts.append(((rx+k+d+4*pull)*sin(b),774-(ry+k+d)*cos(b)-pull*8,t-pull*3,wid0*r))
            pts[0]=(*pts[0][:2],pts[0][2]+7,1.6)
            lock('Layer %02d | curl %02d'%(layer+1,j+1),pts,seed,.69+rand(.11))
    for i in range(7):
        x=(i-3)*9
        h=227-abs(x)*.35+rand(4)
        lock('Nape | return %d'%i,[(x*1.3,803,175,6),(x*1.4,806,191,15),(x*1.26,800,208,13),(x,794,h,2)],i+200)
    group('03b | Hair • swept fringe')
    # Asymmetric silhouette strokes specified in both reference projections.
    for side in [-1,1]:
        for i,seq in enumerate([
          [(54,759,111,7),(61,756,137,14),(59,754,158,9),(57,755,178,2)],
          [(56,753,87,6),(74,767,111,15),(79,768,136,12),(73,773,157,2)],
          [(58,721,84,6),(72,729,105,15),(73,736,129,12),(66,745,150,2)],
          [(48,701,72,6),(61,707,93,15),(60,712,119,12),(61,726,139,2)],
          [(37,710,63,6),(62,710,73,15),(81,735,94,10),(94,752,115,1.5)],
          [(18,718,54,5),(45,710,63,12),(63,710,78,13),(75,715,100,1.3)],
          [(27,736,52,6),(52,730,58,13),(73,742,69,9),(88,752,88,1.3)],
          [(25,744,51,4),(48,740,51,11),(65,747,56,10),(80,763,54,1.45)]]):
            seed+=1
            pts=[(side*(x+rand(2)),y+rand(3),t+rand(5),w) for x,y,t,w in seq]
            lock('Temple | %s %02d'%('R' if side>0 else 'L',i),pts,seed)
    for i,seq in enumerate([
      [(-20,718,58,6),(-46,705,75,14),(-53,702,103,12),(-58,711,129,2)],
      [(-12,709,65,6),(-35,696,85,14),(-39,690,111,9),(-47,689,133,1.6)],
      [(19,708,61,5),(31,694,79,15),(43,697,102,10),(38,701,119,1.6)],
      [(12,709,59,6),(14,693,79,16),(13,688,105,13),(6,686,129,1.6)],
      [(-2,709,61,5),(-17,693,77,14),(-21,685,100,10),(-17,682,120,2)],
      [(19,700,55,6),(8,692,79,16),(2,684,110,12),(-10,681,126,6),(-20,680,133,1.7)],
      [(14,713,54,5),(-7,694,63,13),(-25,687,79,13),(-36,691,100,1.9)],
      [(2,720,52,6),(-18,703,55,13),(-43,704,72,12),(-53,704,91,1.5)],
      [(28,714,51,6),(38,696,63,14),(47,690,87,11),(57,692,102,1.8)],
      [(31,736,63,4),(49,714,63,11),(64,700,77,7),(76,704,93,1.6)],
      [(27,731,47,5),(21,708,54,13),(17,693,71,11),(1,686,86,1.6)],
      [(18,729,53,4),(1,713,51,12),(-16,704,53,10),(-25,701,65,2)],
      [(18,760,53,7),(6,740,39,11),(-18,731,35,9),(-38,733,40,2)],
      [(33,763,58,6),(39,751,45,9),(32,753,30,1.6)],
      [(23,734,52,7),(27,732,38.97,11),(15,732,28.215,7),(1,733,25.97,2)],
      [(3,756,57,7),(-23,752,48,13),(-46,745,50,10),(-62,729,55,8),(-82,730,53,2)],
      [(-5,775,51,7),(-12,795,41,12),(-28,818,50,11),(-52,833,69,2)],
      [(12,759,46,7),(19,786,38,12),(21,806,52,12),(17,827,72,2)],
      [(-5,760,55,6),(-9,742,49,11),(-13,738,39,7),(-16,730,29,1.6)],
      [(9,762,55,4),(19,774,39,11),(36,793,53,14),(58,810,66,8),(68,825,78,1.8)],
      [(17,769,55,3),(33,747,38,10),(52,748,49,11),(66,751,63,2)],
      [(5,762,59,5),(0,749,43,12),(-17,756,32,9),(-36,769,44,3)]]):
        seed+=1
        if i in (3,4,5):seq=[(x,y+5,t,w*.95) for x,y,t,w in seq]
        if i==10:seq=[(x,y-6,t-2,w*1.07) for x,y,t,w in seq]
        if i==12:seq=[(x,y-11,t,w) for x,y,t,w in seq]
        if i==15:seq[-1]=(-74,743,55,2.8)
        if i==1:seq=[(x-2,y,t-1.3,w*.87) for x,y,t,w in seq]
        if i==4:seq=[(x+2,y,t-4,w) for x,y,t,w in seq]
        if i==8:seq=[(x-3,y-6,t+1,w) for x,y,t,w in seq]
        if i==9:seq=[(x+2,y+6,t+2,w) for x,y,t,w in seq]
        if i==18:seq=[(x,y+9,t+2,w) for x,y,t,w in seq]
        lock('Crown stroke | %02d'%i,seq,seed)

def glasses():
    g=group('03c | Sunglasses • hide this collection')
    holder=bpy.data.objects.new('Shades | assembly',None)
    holder.empty_display_size=.01
    holder.parent=clay.root
    g.objects.link(holder)
    kw=dict(mirror=True,owner=holder)
    outer=[(5,150),(9,143),(27,139.6),(48,139.3),(61,141),(64,146),(60,157),(56,170),(50,177.4),(37,180.7),(22,180),(14,176.3),(9,168)]
    inner=[(11,151),(15,146.4),(28,144),(46,144.4),(54,146),(56,150),(55,157),(52,168),(47,173),(36,175.6),(24,175.4),(17.4,172),(13.8,166)]
    op=rows(outer,4,True)
    ip=rows(inner,4,True)
    def point(x,t,d):return (x,686.5+.00278*x*x+.13*(t-141)+d,t)
    loops=[]
    for r,d in [(0,2),(.05,.65),(.27,0),(.75,0),(.94,.45),(1,1.3),(1,6),(.9,7.5),(.1,7.5),(0,6)]:
        loops.append([point(mix(x,u,r),mix(t,v,r),d) for (x,t),(u,v) in zip(op,ip)])
    surface('Shades | acetate rim',loops,wrap=True,**kw)
    lines=[]
    for f,d in [(.05,-.45),(.4,-.06),(.7,.7),(.9,1.6),(1.035,2),(1.04,4.3),(.98,4.6),(.7,3.2),(.4,2.5),(.05,2.3)]:
        lines.append([point(mix(33,x,f),mix(159,t,f),d) for x,t in ip])
    surface('Shades | convex lens',lines,caps=True,**kw)
    pipe('Shades | bridge',[(-11,692,152,5,4),(-6,690,150,5,4.6),(0,690,149.6,4.9,4.5),
         (6,690,150,5,4.6),(11,692,152,5,4)],n=16,owner=holder)
    pipe('Shades | brow lug',[(55,699,145,5,4),(62,699,145,5.2,5),(65,702,146,5,4)],n=12,**kw)
    pipe('Shades | temple',[(64,700,146,5.3,3.5),(65,709,146,5.5,3.4),(66,735,148,4.8,3.2),(66,762,151,4,2.9),
        (65,781,153,3.4,2.4),(62,791,160,3.4,2.6),(60,796,178,4,3),(60,795,180,2,1.6)],ref=(1,0,0),n=12,**kw)
    loft('Shades | hinge',[(t,66,706,r,r) for t,r in [(140,1.8),(141,3.7),(151,3.7),(152,2)]],n=16,**kw)
    oval('Shades | front rivet',(59,695.4,146),(2.8,1.5,1.47),n=16,**kw)
    oval('Shades | hinge rivet',(69,706,146),(1.6,1.82,1.82),n=16,**kw)
    oval('Shades | nose pad',(9,697,160),(3.1,5,7),rot=Matrix.Rotation(-.28,3,'Y'),n=16,**kw)
    # Rebase all origins at the bridge for ergonomic assembly transforms.
    delta=xyz((0,690,149))
    holder.location=delta
    for ob in g.objects:
        if ob!=holder:ob.location-=delta

def make():
    curls()
    glasses()
