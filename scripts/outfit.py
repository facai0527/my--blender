from clay import *
import clay

def grid(name,fn,n,m,thick=2.5,bev=.65,mirror=True,sub=1):
    return surface(name,[[fn(i/n,j/m) for j in range(m+1)] for i in range(n+1)],loop=False,
                   mirror=mirror,sub=sub,thick=thick,bev=bev)
def welt(name,p,r=.9,mirror=True,ref=(0,1,0),closed=False,steps=1):
    return pipe(name,p,r=r,n=8,ref=ref,closed=closed,steps=steps,mirror=mirror)
def track(name,func,r=.8,qty=30,**kwargs):
    return welt(name,[func(i/qty) for i in range(qty+1)],r,**kwargs)
def button(name,pos,norm=(0,-1,0),r=6.5,mirror=False):
    n=V(norm).normalized()
    u=axis(n,(0,0,1))
    v=n.cross(u)
    series=[(-2,.56),(-.6,.86),(0,.98),(1.8,1.03),(3.5,.93),(4.2,.77),(4.2,.60),(4,.4),(4.45,.11)]
    surface(name,[[V(pos)+n*h+r*k*(u*sin(a)+v*cos(a)) for a in angles(20)] for h,k in series],
            caps=True,mirror=mirror,pivot=pos)
def cloth_press(t,c,w,d):
    v=(t-c)/w
    return d*(.69*ga(v+.92)-ga(v)+.46*ga(v-1.1))

def tee():
    group('04a | Henley • inner layer')
    profile=[(270,35,742,809),(280,43,738,813),(297,80,718,822),(320,101,704,827),
            (346,99,699,831),(382,93,695,831),(430,86,692,827),(478,87,689,826),
            (519,91,688,829),(538,90,687,829),(544,91,686,829),(557,92,686,828),(559,92,687,828)]
    def at(a,v,off=0):
        q=clamp(a*5.35)
        t0=271+25*(1-ease(a/1.5))+29*(1-q)**1.35
        t=mix(t0,559,v)
        w,f,b=interp(profile,t)
        neck=ease((t-t0)/43)
        x=mix(42,w,neck)*sin(a)
        y=mix(f-5,b,.5-.5*cos(a)) if t<344 else mix(f-5*(1-ease((t-344)/34)),b,.5-.5*cos(a))
        y-=off*cos(a)
        x+=off*sin(a)
        y+=cos(a)*ease((t-358)/85)*(1-ease((t-526)/21))*(1.58*sin(t*.114+2*cos(a*6))+.6*sin(.204*t+a*6))
        return V((x,y,t))
    seq=[0,.006,.02,.045,.059,.075,.1,.15,.2,.3,.4]+[.411+.589*j/34 for j in range(35)]
    ang=[0,.015,.055,.123,.17,.19,.22,.26,.3]+[.35+(pi-.35)*j/36 for j in range(37)]
    surface('Knit | V slit body',[[at(a,v) for a in ang] for v in seq],loop=False,mirror=True,thick=1.8,bev=.6)
    surface('Knit | neck binding',[[at(a,v,1.65) for a in ang] for v in [0,.008,.034,.044]],loop=False,mirror=True,thick=2.26,bev=.62)
    surface('Knit | bottom band',[[at(a,v,1) for a in ang] for v in [.94,.95,.99,1]],loop=False,mirror=True,thick=1.8,bev=.55)

# Garment shells are cut from superelliptic sections; stitching and pocket
# pieces use the same local coordinates as the cloth they are sewn onto.
jdata=[(262,38,740,810,37),(274,55,734,817,39),(284,79,728,823,42),
       (296,103,722,828,44),(309,115,711,833,40),(320,115,705,837,36),
       (343,111,697,839,29),(365,105,692,842,27),(399,100,686,842,26),
       (425,98,683,842,27),(454,98,679,842,29),(481,99,675,842,31),
       (502,103,671,842,34),(518,105,669,842,36),(528,103,671,841,37),
       (534,101,673,839,38),(543,103,671,840,39),(562,103,670,839,42)]
e=.819
def jpoint(t,a,off=0):
    w,f,b,g=interp(jdata,t)
    fade=ease((t-329)/90)*(1-ease((t-510)/30))
    d=fade*(1.45*sin(18*a+t*.024)+.9*sin(26*a-t*.044)+.57*sin(t*.107+a*13))
    d+=cloth_press(t,526+3*sin(7*a),7,1.8)
    x=(w+off+d)*sp(sin(a),e)
    y=(b+f)*.5-((b-f)*.5+off+d)*sp(cos(a),e)
    return V((x,y,t))
def jangle(t,x):
    w=interp(jdata,t)[0]
    return math.asin(clamp(x/w)**(1/e))
def jp(t,x,d=0,back=False):
    a=jangle(t,x)
    return jpoint(t,pi-a if back else a,d)
def gap(t):return interp(jdata,t)[3]
def coat():
    group('04b | Denim • jacket panels')
    arr=[262,264,270,274,280,284,290,296,301,309,315,320,330,340,350,365,380]+list(range(387,530,6))+[531,535,542,557,561,562]
    def panel(t,v,d=0):
        return jpoint(t,mix(jangle(t,gap(t)),pi,v),d)
    surface('Jacket | open shell',[[panel(t,j/64) for j in range(65)] for t in arr],
            loop=False,mirror=True,thick=3.1,bev=1)
    def band(u,v):
        a=mix(jangle(538+24*u,37+5*u),pi,v)
        t=531+30*u+10*max(cos(a),0)**4
        return jpoint(t,a,3.1)
    grid('Jacket | waistband',band,7,76,4,1.3)
    for i in [.12,.89]:
        track('Band | piping',lambda v: band(i,v)+V((sin(v*pi)*2.15,-cos(v*pi)*2.15,0)),.91,66)
    for idx in [0,1,2]:
        def stripe(u,v):
            t=mix([318,419,407][idx],542 if idx==0 else 533,u)
            x=gap(t)+v*18 if idx==0 else (57+14*u+v*6 if idx==1 else 90-1.5*u+v*5)
            if t<340:x+=v*4
            return jp(t,x,2.34)
        grid(['Placket | facing','Front | princess seam','Front | side seam'][idx],stripe,40,6,2.7,.78)
        for j in [.12,.88]:
            track('Front | fell seam',lambda u:stripe(u,j)+V((.68,-1.12,0)),.67,41)
    for t in [385,441,497,555]:
        x=gap(t)+9
        p=jp(t,x,4.7)
        button('Jacket | stud',(-p.x,p.y,p.z),(-.29,-1,0),7)
        welt('Placket | buttonhole',[jp(t,x+i,5 if t==555 else 4) for i in [-6,-3,3,6]],1.13,mirror=False)
    # Double breast patch pockets, peaked flaps and the upper yoke edge.
    def pk(u,v,flap=False):
        x=mix(52,97,v)+(v-.5)*(4 if flap else -5)*u
        t=351+3*(2*v-1)**2+u*((22 if flap else 61)+(12 if flap else 13)*(1-abs(2*v-1)))
        d=2.35+1.62*sin(pi*v)*sin(pi*u)+.8*sin(pi*v)
        if flap:d=5+1.85*sin(pi*v)+1.83*u
        return jp(t,x,d)
    for k in [False,True]:
        grid('Chest | shaped flap' if k else 'Chest | pentagonal pocket',lambda u,v:pk(u,v,k),12,18,3,1)
        track('Chest | pocket hem',lambda v:pk(.944,v,k)+V((.8,-1.25,0)),.74)
        for j in [.07,.93]:track('Chest | side stitch',lambda u:pk(u,j,k)+V((.85,-1.12,0)),.6)
    button('Chest | tack',pk(.61,.5,True),(.56,-.85,0),6.45,True)
    grid('Chest | shoulder yoke',lambda u,v:jp(346+7*u+4*v*v,43+55*v,1.2+3.2*u),4,24,3,1)
    welt('Chest | upper seam',[jp(349+4*(i/24)**2,44+54*i/24,4.6) for i in range(25)],1.35)
    grid('Hip | inset welt',lambda u,v:jp(456+65*u+v*4,89+6*u+v*6,2.3),14,4,2.5,.76)
    # Back yoke and long curved panel seams.
    def back(u,v):
        a=pi-v*1.41
        t=mix(277+21*v,324+16*v*v,u)
        return jpoint(t,a,2.7)
    grid('Back | curved yoke',back,13,36,3.15,.95)
    for u in [.89,1]:
        welt('Back | yoke welt',[V((side,1,1))* (back(u,j/40)+V((1.5*sin(j/40*1.41),1.5*cos(j/40*1.41),0))) for side in (-1,1) for j in (range(40,0,-1) if side<0 else range(41))],1.02,mirror=False)
    def princess(u,v):
        return jp(mix(328,532,u),71-16*ease(u*1.15)+6*v,2.2,True)
    grid('Back | double fell',princess,38,4,2.5,.74)
    track('Back | binding',lambda u:princess(u,.15)+V((.7,1,0)),.81)
    collar()
    sleeves()

def collar():
    group('04c | Collar • lapels')
    # Each triple defines the roll line, swollen mid-section and the outer free edge.
    seq=[[(0,804,246),(0,817,256),(0,821,271)],
         [(20,799,247),(30,813,257),(41,815,271)],
         [(30,793,251),(48,799,260),(65,802,275)],
         [(35,773,256),(55,774,267),(75,781,283)],
         [(36,751,265),(57,748,277),(80,754,291)],
         [(39,732,276),(60,727,289),(85,730,300)],
         [(42,719,289),(60,716,299),(89,721,305)],
         [(44,715,296),(58,712,303),(89,720,306)]]
    edges=[spline(x,3) for x in zip(*seq)]
    grid1=[]
    for a,b,c in zip(*edges):
        grid1.append(spline([a,b,c],4))
    surface('Collar | folded leaves',grid1,loop=False,thick=5.4,bev=1.6,mirror=True)
    welt('Collar | perimeter',[v[-2]+V((.5,.3,-2.78)) for v in grid1],1.18,ref=(0,0,1))
    # Collar stand returns to the neckline rather than ending in a free lip.
    surface('Collar | inner stand',[[p.lerp(V((p.x*1.14,775+(p.y-775)*1.13,284+max(0,774-p.y)*.39)),k) for p in edges[0]] for k in (0,.1,.35,.85,1)],loop=False,mirror=True,thick=3.8,bev=.94)
    leaf=[[(44,718,286),(49,716,287),(53,717,290)],
          [(39,711,302),(45,708,302),(51,711,302)],
          [(34,705,315),(48,699,315),(60,704,316)],
          [(29,699,340),(36,695,333),(47,697,329)],
          [(26,693,363),(30,692,355),(36,692,345)],
          [(26,687,389),(27,686,384),(29,686,381)]]
    lap=[spline(x,3) for x in zip(*leaf)]
    zz=[spline([a,b,c],3) for a,b,c in zip(*lap)]
    surface('Collar | turned lapel',zz,loop=False,mirror=True,thick=4,bev=1.33)
    welt('Lapel | bound edge',[v[-2]+V((0,-1.95,0)) for v in zz],.9)

sdata=[(302,107,781,6,8),(305,108,781,15,19),(312,108,781,24,28),
    (323,109,782,30,34),(338,111,783,33,37),(366,118,783,34,37),
    (398,129,784,35,38),(418,137,785,36,39),(433,141,783,34,36),
    (448,147,780,34,37),(464,153,777,36,39),(477,157,772,34,39),(501,167,764,34,39),
    (516,173,762,34,39),(529,178,758,32,37),(542,182,755,28,33),
    (548,184,754,27,31),(563,189,750,28,32)]
def sleeve(t,a,d=0,cuff=False):
    x,y,w,l=interp(sdata,t)
    q=sin(a)
    p=cos(a)
    k=.39*ease((t-300)/112)
    r=cloth_press(t,437-15*q+7*p,11,4.6)+cloth_press(t,482+15*q-4*p,12,3.9)
    r+=cloth_press(t,512-8*q,10,2.1)+cloth_press(t,407+11*q,12,1.6)
    r+=ease((t-350)/60)*(1-ease((t-530)/12))*(.9*sin(5*a+t*.055)+1.05*sin(7*a-.023*t))
    r+=ease((t-499)/38)*(2.3*sin(9*a+t*.075)+1.6*sin(6*a))
    k0=ease((t-518)/17)
    w,l,r=mix(w,26,k0),mix(l,31,k0),r*(1-k0)
    if cuff:w,l,r=28.8,34,0
    u=(w+r+d)*q
    return V((x+u,y-(l+r+d)*p,t-k*u+.095*p*l))
def sleeves():
    group('04d | Sleeves • cuffs')
    ts=[302,305,309,315,323,333,345,357,369,381]+list(range(385,546,4))+[548]
    surface('Sleeve | bent elbow',[[sleeve(t,a) for a in angles(48)] for t in ts],mirror=True,thick=3,bev=1.1)
    ts=[532,533,535,542,553,560,562,563]
    surface('Cuff | split band',[[sleeve(t,a,1.5,True) for a in angles(48)] for t in ts],mirror=True,thick=4.8,bev=1.5)
    for t in [536,559]:
        welt('Cuff | seam',[sleeve(t,a,3.75,True) for a in angles(56)],1.04,closed=True,ref=(.4,0,1))
    button('Cuff | stud',sleeve(556,2.31,4,True),(.72,.71,-.3),7,True)
    grid('Sleeve | gauntlet',lambda u,v:sleeve(498+37*u,1.92+.2*u+.15*v,1.6),10,4,2.4,.7)
    # Follow the actual overlap of the dress sleeve with the curved bodice.
    def stitch(t,front):
        cx,cy,w,l=interp(sdata,t)
        sg=-1 if front else 1
        def diff(u):
            return sg*(jp(t,u,0,not front).y-cy)-l*sqrt(max(0,1-((u-cx)/w)**2))
        lo,hi=cx-w*.98,min(cx+.4*w,interp(jdata,t)[0])
        for k in range(14):
            md=(lo+hi)*.5
            if diff(md)>0:lo=md
            else:hi=md
        return jp(t,hi,2.48,not front)
    path=[stitch(t,True) for t in range(351,307,-3)]
    path.extend([V((111,767,304)),V((111,781,301)),V((111,798,305))])
    path.extend([stitch(t,False) for t in range(309,342,3)])
    welt('Shoulder | armscye',path,2.36,steps=2,ref=(1,0,0))
    welt('Shoulder | seam',[(49,779,270),(59,780,277),(82,781,285),(102,781,295),(112,781,303)],2,steps=4,ref=(0,0,1))

def make():
    tee()
    coat()
    import trousers,shoes
    trousers.make()
    shoes.make()
