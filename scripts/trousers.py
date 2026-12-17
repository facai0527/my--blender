from clay import *
from outfit import grid,track,welt,cloth_press

# Draped trousers, branching into two tubes from a shared inseam saddle.
seat=[(505,80,699,819),(520,86,695,822),(549,90,692,825),(568,91,691,826),
      (585,93,692,824),(604,94,695,820),(618,95,698,816)]
leg=[(618,47.8,757,46.8,59),(629,48.3,757,46.9,59),(652,50,758,47.6,58),
     (675,51,759,47.6,57),(706,54,761,44.5,55),(733,56,764,44.5,53),
     (755,58,765,44.5,53),(771,59,766,45,53),(790,60,767,42,51),
     (811,62,769,42.7,52),(837,63,771,44,52),(864,65,772,41,50),(881,66,773,43,49),
     (895,67,773,48,51),(906,67,773,47,50),(917,67,771,39,46),
     (923,67,770,40,47),(940,67,770,39,46),(949,67,770,39,46)]
def seatpt(t,a,d=0):
    w,f,b=interp(seat,t)
    h=t-max(0,(t-570))*.18*sin(a)**2
    x=(w+d)*sp(sin(a),.86)
    y=(b+f)*.5-((b-f)*.5+d)*sp(cos(a),.86)
    y+=cos(a)*ease((t-575)/50)*(4.8*ga(x/10)-2*ga((x-43)/25))
    return V((x,y,h))
def legpt(t,a,d=0):
    x,y,w,l=interp(leg,t)
    q=sin(a)
    p=cos(a)
    m=ease((t-620)/50)*(1-ease((t-902)/21))
    r=1.2*sin(5*a+t*.029)+.8*sin(8*a-t*.025)+.6*sin(11*a+.013*t)
    r+=cloth_press(t,657+17*q,11,2.5)*max(0,p)
    r+=cloth_press(t,739-18*q+9*p,16,3.6)*(.85-.4*p)
    r+=cloth_press(t,780+20*q+4*p,14,4.5)*(.75+.38*q)
    r+=cloth_press(t,827-15*q-6*p,16,4.2)*(.64-.46*q)
    r+=cloth_press(t,870-18*q+7*p,12,6.3)*(.8+.36*q)
    r+=cloth_press(t,899+11*q-10*p,8.5,7.5)
    r+=2*sin(4*a+.026*t)*ease((t-791)/110)
    amp=d+r*m
    h=t-ease((t-903)/39)*max(0,p)**3*19+10*(1-ease((t-618)/24))*max(-q,0)**3
    return V((x+(w+amp)*q,y-(l+amp)*p,h))
def make():
    group('04e | Jeans • bifurcated denim')
    net=Net()
    ids=net.surface([[seatpt(t,j*pi/48) for j in range(49)] for t in [505,507,520,541,558,570,581,594,604,611,618]],False)
    prev=ids[-1]+net.line([(0,812-j*6.9,618+6*sin(j*pi/16)) for j in range(1,16)])
    ts=[624,632,640,652,663,675,685,695,705]+list(range(712,926,5))+[930,939,946,949]
    for t in ts:
        pts=[legpt(t,(j-8)*pi/32) for j in range(64)]
        if t<640:
            pts=[V(net.verts[prev[j]]).lerp(p,.28 if t==624 else .74) for j,p in enumerate(pts)]
        ring=net.line(pts)
        net.join(prev,ring)
        prev=ring
    shell=net.finish('Jeans | continuous crotch',mirror=True,sub=1,thick=2.65,bev=.81,pivot=(0,764,571))
    blend=shell.vertex_groups.new(name='Blend seat')
    for j,p in enumerate(net.verts):
        k=ga((p[2]-618)/18)*ease((p[0]-6)/25)
        if k>.03:blend.add([j],k,'REPLACE')
    mod=shell.modifiers.new('Ease into thigh','SMOOTH')
    mod.factor=.7
    mod.iterations=7
    mod.vertex_group=blend.name
    shell.modifiers.move(len(shell.modifiers)-1,1)
    surface('Jeans | rolled hem',[[legpt(t,a,1.35) for a in angles(48)] for t in [923,924,928,939,946,948,949]],mirror=True,thick=3.8,bev=1.24)
    for t in [927,946]:
        welt('Jeans | hem seam',[legpt(t,a,3.13) for a in angles(60)],.82,closed=True,ref=(0,0,1))
    def inseam(u,v):
        t=618+306*u
        return legpt(t,pi/2+.12*v+.028*sin(t/28),2)
    grid('Jeans | outseam',inseam,72,4,2.6,.7)
    for v in [0,1]:
        track('Jeans | seam cord',lambda u:inseam(u,v)+V((1.05,0,0)),.72,80,ref=(1,0,0))
    track('Jeans | hip seam',lambda u:seatpt(530+88*u,pi/2+.09,2),1.7,ref=(1,0,0))
    def pocket(u,v):
        x=24+54*v+4*u
        t=542+u*(63+14*(1-abs(v*2-1)))
        return seatpt(t,pi-math.asin((x/interp(seat,t)[0])**(1/.86)),2.53)
    grid('Jeans | rear patch',pocket,14,16,3.2,1)
    for i in [.06,.94]:
        track('Patch | vertical seam',lambda u:pocket(u,i)+V((.9,1.25,0)),.74)
    track('Patch | peak seam',lambda v:pocket(.94,v)+V((.8,1.25,0)),.89)
    track('Jeans | seat rise',lambda u:seatpt(543+74*u,pi-.035,1.45),1.16)
    grid('Jeans | fly shield',lambda u,v:seatpt(533+66*u,.18*v,2.9),10,6,2.5,.6,False)
    welt('Jeans | fly seam',[(4,688,552),(17,688,556),(17,689,590),(13,690,597),(2,690,600)],1,False,steps=4)
    track('Jeans | slant pocket',lambda u:seatpt(546+48*u,.83+.65*u,2),1.9)
