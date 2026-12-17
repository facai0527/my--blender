from clay import *
import clay

def headbase(g,detail,n):
    if detail:
        from face import skull
        return skull(g,n)
    seq=[(57,4,763,769),(60,23,739,795),(78,53,706,825),
         (107,64,695,842),(133,65,693,844),(161,61,699,838),
         (182,60,694,826),(202,55,690,807),(221,48,693,798),
         (236,37,693,794),(245,23,702,786),(246,11,711,777),
         (237,24,735,798)]
    if clay.rev:
        seq[6:]=[(182,61,693,831),(201,56,690,821),(220,50,693,810),
                 (235,42,694,804),(244,28,700,800),(246,18,713,799),(235,27,738,798)]
    grid=[]
    for j,(t,w,f,b) in enumerate(seq):
        line=[]
        for k in range(n+1):
            a=pi*k/n
            x=w*sin(a)
            y=mix(f,b,.5-.5*cos(a))
            h=t-(1-cos(a))*[0,0,0,0,0,0,2,5,10,14,15,12,4][j]
            y-=10*ga(x/12)*ga((t-179)/16)*max(0,cos(a))
            line.append((x,y,h))
        grid.append(line)
    ids=g.surface(grid,loop=False)
    g.faces.append(ids[0])
    return ids[-1]

def anatomy(detail=False):
    group('01 | Body • continuous cage')
    g=Net()
    n=32
    prev=headbase(g,detail,n)
    torso=[(239,29,741,799),(251,29,743,800),(268,30,747,804),
           (278,35,745,808),(288,58,737,811),(297,88,727,815),
           (306,101,718,818),(321,106,711,820),(345,103,705,823),
           (368,96,703,824),(383,87,702,825),(408,80,702,822),
           (449,75,704,818),(479,73,702,816),(521,78,701,818),
           (549,82,705,820),(572,85,710,821),(590,84,714,819),
           (607,84,718,813)]
    if detail:torso[0]=(245,29,741,799)
    rings=[]
    for i,(t,w,f,b) in enumerate(torso):
        line=[]
        for j in range(n+1):
            a=pi*j/n
            x=w*sin(a)
            y=mix(f,b,(1-cos(a))*.5)
            h=t
            h+=ga((t-297)/14)*sin(a)**2*7
            y-=max(cos(a),0)*(3*ga((x-36)/26)*ga((t-373)/33)+3*ga((t-505)/46))
            y+=max(-cos(a),0)*5*ga((x-39)/25)*ga((t-586)/35)
            if t>570:h-=(t-570)*.42*sin(a)**2
            line.append((x,y,h))
        ids=g.line(line)
        g.join(prev,ids,False,range(10,22) if 6<=i<=10 else None)
        rings.append(ids)
        prev=ids
    # Shoulder socket: a 34-edge boundary joined directly into the arm.
    edge=rings[5][10:23]+[r[22] for r in rings[6:10]]+rings[10][22:9:-1]+[r[10] for r in rings[9:5:-1]]
    edge=edge[-2:]+edge[:-2]
    arm(g,edge)
    base=rings[-1]
    bridge=g.line([(0,y,h) for y,h in [(808,609),(795,614),(783,616),(769,618),(755,618),(741,616),(727,610)]])
    prev=base+bridge
    for t,x,y,w,d in [(610,43,763,42,51),(625,43,762,41,51),(645,46,761,38.5,49),
        (687,52,762,35,44),(726,56,760,32,38),(746,57,758,32,37),
        (757,58,758,32,37),(770,59,760,30,36),(785,60,763,31,38),
        (816,62,770,33,39),(840,63,774,32,37),(891,65,775,23,27),
        (917,66,775,22,24),(932,66,774,23,26),(945,67,766,24,35),
        (957,69,749,26,52),(968,72,735,30,67),(975,73,734,31,68),
        (980,73,734,29,63),(982,73,734,26,61)]:
        line=[]
        for j in range(40):
            a=(j-6)*tau/40
            q=clamp((t-934)/34)
            xx=x+w*sin(a)*(1+q*.13*cos(a))+10*q*cos(a)
            yy=y-d*cos(a)
            yy+=3*ga((t-769)/14)*max(0,-cos(a))
            line.append((xx,yy,t))
        ids=g.line(line)
        g.join(prev,ids)
        prev=ids
    g.faces.append(prev)
    skin=g.finish('Anatomy | scalp to soles • shared loops',mirror=True,sub=2 if not detail else 1,pivot=(0,762,574))
    blend=skin.vertex_groups.new(name='Transitions | hand and jaw')
    for j,p in enumerate(g.verts):
        x,y,t=p
        k=ga((t-602)/7)*ease((x-158)/25)
        if detail:k+=ease((y-718)/27)*ga((t-234)/9)*ease((t-210)/14)
        if k>.03:blend.add([j],k,'REPLACE')
    mod=skin.modifiers.new('Blend small transitions','SMOOTH')
    mod.vertex_group=blend.name
    mod.factor=.56
    mod.iterations=9
    if not detail:oval('Ear | blockout',(69,781,178),(18.5,21,26),rot=Matrix.Rotation(.33,3,'Y'),mirror=True)

def arm(g,prev):
    wrist=[]
    for t,x,y,w,d,k in [(324,101,775,26,32,.60),(337,107,779,28,33,.48),
        (359,116,781,29,33,.36),(390,126,783,28,32,.34),
        (426,138,784,24,27,.36),(440,142,783,24,28,.38),(452,147,780,24,27,.4),
        (464,152,776,26,30,.4),(488,162,767,26,29,.41),(524,176,758,21,25,.4),
        (546,184,753,18,23,.37),(557,188,750,17,23,.34),(566,191,748,17,25,.31),
        (581,199,745,16,31,.24),(593,204,743,14,32,.12),(601,207,742,12,31,.07)]:
        line=[]
        for a in angles(34):
            line.append((x+w*sin(a),y-d*cos(a),t-k*w*sin(a)+.13*(y-750)*cos(a)))
        ids=g.line(line)
        g.join(prev,ids,skip=[j%34 for j in range(-7,0)] if t in [581,593] else None)
        wrist.append(ids)
        prev=ids
    a,b,c=wrist[-4:-1]
    last=a[-7:]+[a[0],b[0],c[0]]+c[-1:-8:-1]+[b[-7]]
    last=last[5:]+last[:5]
    for x,y,t,w,d in [(185,718,585,10.7,12),(181,712,593,9.3,10),(179,708,601,8,8.7),
                      (178,706,611,7.8,8),(178,705,618,7.6,7.9),(178,705,623,5,5),(178,705,624,2,2)]:
        ids=g.line([(x+w*sin(q),y-d*cos(q),t) for q in angles(len(last))])
        g.join(last,ids)
        last=ids
    g.faces.append(last)
    oval('Nail | thumb',(178,697.7,616),(5,.9,5.4),mirror=True,n=16)
    # Four fingers share their interdigital webs and knuckle loops.
    # Re-space the last 34 points into two rows of 17 vertices.
    line=[]
    for j in range(34):
        i=j if j<=16 else 33-j
        u=i/16
        line.append((208+(1 if j<=16 else -1)*(4+6*sin(pi*u)),712+60*u,598+5*sin(pi*u)))
    ring=g.line(line)
    g.join(prev,ring)
    for i in range(4):
        idx=list(range(4*i,5+4*i))
        ids=[ring[k] for k in idx]+[ring[33-k] for k in reversed(idx)]
        y=719+i*15.4
        end=[652,658,656,648][i]
        for f,x,w in [(0,208,8.9),(.23,208.5,8.5),(.44,207,8.2),(.56,205,8),(.8,201,7.5),(.92,199,6.9),(.99,198,4.2),(1,198,1.9)]:
            t=mix(607-3*(i in (0,3)),end-1,f)
            line=[]
            for a in angles(len(ids)):
                a+=.38
                line.append((x+w*sin(a)-i*.7,y-(7.65*w/8.9)*cos(a)+(i-1.5)*f*.8,t))
            new=g.line(line)
            g.join(ids,new)
            ids=new
        g.faces.append(ids)
