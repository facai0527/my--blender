from clay import *
from outfit import grid,welt,track

def center(y):return 66+.157*(775-y)
footprint=[(652,0),(654,13),(658,23),(666,32),(681,37),(707,38.5),(727,37),(749,34),
            (770,33.5),(789,33),(803,29.8),(812,22),(816,12),(817,0)]
vamp=[(653,978),(656,970),(663,964),(681,959),(701,951),(720,939),(737,926),
      (757,921),(777,926),(797,927),(809,930),(813,943),(815,958),(816,973)]
def upper(y,a,d=0):
    w=interp(footprint,y)[0]-2
    top=interp(vamp,y)[0]
    rise=(985-top)
    x=center(y)+(w+d)*sp(sin(a),.84)
    t=985-rise*sp(cos(a),.81)-d*cos(a)
    return V((x,y,t))
def on(y,u,d=0):
    return upper(y,math.asin(sp(u,1/.84)),d)
def make():
    group('04f | Shoes • low tops')
    # Pattern-built outsole with a toe spring and a narrow welt groove.
    border=rows([(w,y) for y,w in footprint]+[(-w,y) for y,w in footprint[-2:0:-1]],4,True)
    def sole(k,t):
        return [(center(y)+x*(1+.014*k),y+.012*k*(y-734),t-(2.6*ease((680-y)/28)+1*ease((y-795)/21)) if t>995 else t) for x,y in border]
    surface('Shoe | layered outsole',[sole(k,t) for k,t in [(-3,981),(.4,981),(1.6,982),(1.85,985),
        (1.77,986),(.96,987),(1.8,988),(1.72,998),(1.37,1001),(.4,1003),(-2,1003),(-6,1003)]],
        mirror=True,caps=True,pivot=(67,775,1003))
    welt('Shoe | foxing bead',sole(1.8,986),.87,ref=(0,0,1),closed=True)
    ys=[654,655,657,660,663,666,671,676,681,688,697,705,716,726,735,745,756,767,780,790,798,803,808,811,813,814,815]
    shoe=Net()
    strip=shoe.surface([[upper(y,(i/32-.5)*pi) for i in range(33)] for y in ys],loop=False)
    for j,y in [(0,653),(-1,816)]:
        last=strip[j]
        for k in [.68,.25]:
            new=shoe.line([(mix(center(y),shoe.verts[i].x,k),y,985+(shoe.verts[i].z-985)*k) for i in strip[j]])
            shoe.join(last,new,False)
            last=new
        toe=shoe.line([(center(y),y,985)])[0]
        for a,b in zip(last,last[1:]):shoe.faces.append((a,b,toe))
    shoe.finish('Shoe | vamp and quarter',mirror=True,thick=3.5,bev=.68)
    grid('Shoe | tongue',lambda u,v:on(696+57*u,(2*v-1)*(.52-.11*u),3.1+1.6*u),17,10,3.9,1)
    for s in [-1,1]:
        grid('Shoe | eyestay',lambda u,v:on(694+61*u,s*(.42-.1*u+.28*v),3.6),18,5,2.4,.7)
        track('Shoe | side panel seam',lambda u:upper(694+70*u,s*(1.01-.3*sin(u*pi)),2),1.12,ref=(1,0,0))
        track('Shoe | counter seam',lambda u:upper(779+16*u,s*(1.54-1.3*u),2),1.06,ref=(1,0,0))
    track('Shoe | toe cap',lambda u:upper(671+16*sin((u-.5)*pi)**2,pi*(u-.5),2.25),1.16,ref=(0,1,0))
    for i,y in enumerate([700,711,722,733]):
        path=[]
        for j in range(13):
            u=j/6-1
            y0=y+3.3*u*(-1)**i+2*(1-u*u)
            v=on(y0,u*.584,5.7+1.9*(1-u*u))
            path.append((*v,3.02,2.05))
            if j in [0,12]:
                oval('Shoe | eyelet',on(y0,u*.58,4.75),(4,4.75,2.5),n=12,mirror=True)
        pipe('Shoe | flat lace',path,ref=(0,.62,1),n=12,steps=2,mirror=True)
