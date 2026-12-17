from clay import *
import clay
from functools import lru_cache

# Front, occiput and width sampled independently of the mandible return.
profile=[
 (54,3,759,766),(57,18,740,787),(65,36,719,808),(81,53,703,827),
 (103,63,695,840),(117,65,693.4,844),(130,65,694,844),
 (143,63,698,842),(154,61,701,840),(165,60.5,699,836),
 (177,60,696,832),(187,58.5,695,827),(196,56.5,693.5,822),
 (205,53.5,692,815),(212,51,693.4,809),(221,46.5,696,802),
 (229,40,696.4,798),(236,33,697.8,796),(241,26.5,701,795),
 (244,21,706,793),(245.4,18,711,792)]
@lru_cache(None)
def shape(t):
    i=0
    while i<len(profile)-2 and t>profile[i+1][0]:i+=1
    p,q,r,s=profile[max(i-1,0)],profile[i],profile[i+1],profile[min(i+2,len(profile)-1)]
    u=clamp((t-q[0])/(r[0]-q[0]))
    k=(r[0]-q[0])*u*(1-u)
    return [mix(q[j],r[j],ease(u))+k*((1-u)*(r[j]-p[j])/(r[0]-p[0])-u*(s[j]-q[j])/(s[0]-q[0])) for j in range(1,4)]

def relief(x,t):
    # All features below are displacements on the SAME connected facial mask.
    # Mirrored gaussian pair to keep a level tangent at the symmetry seam.
    def pair(u,d):return ga((x-u)/d)+ga((x+u)/d)
    y=-3.8*pair(32,19)*ga((t-132)/9)                 # supraorbital
    y+=3*pair(51,12)*ga((t-145)/20)                  # temporal hollow
    y-=1.4*pair(30,19)*ga((t-155)/11)
    y-=5.9*pair(36,20)*ga((t-182)/17)                # cheek roll
    y-=2*ga(x/27)*ga((t-207)/17)
    y-=2.2*ga(x/17)*ga((t-231)/9)
    # Alar fold, tip, paired nares, dorsum and columella.
    y-=9*ga(x/9.6)*ga((t-163)/18)
    y-=14.4*exp(-((x/13.6)**2+((t-181)/11.9)**2)**1.48)
    y-=7.95*pair(12.7,5.2)*ga((t-182.5)/7)
    y+=2*pair(17.7,1.9)*ga((t-183.5)/5.6)
    y+=5.6*pair(9.3,3.6)*ga((t-187.75+.29*(x-9.3))/1.43)
    y-=3.9*ga(x/6.6)*ga((t-188.6)/3.7)
    y+=.8*ga(x/11)*ga((t-193.2)/2)
    y-=.86*pair(4,2.9)*ga((t-197)/5.5)
    # Smile line is incised between two modelled lobes with a cupid's bow.
    c=210-.0023*x*x-.32*ga((x-9)/6)
    a=ease((24-x)/14)
    y-=a*(2.59+1.42*pair(6,4))*ga((t-c+3.15+1.15*pair(6,5))/4.53)
    y-=a*4.2*ga((t-c-4.2)/4.87)
    y+=3.9*ease((24-x)/9)*ga((t-c)/.92)
    y+=1.9*pair(22,3)*ga((t-208)/2.2)
    y+=1*ga(x/13)*ga((t-220)/2.65)
    return y

def mask(t,a):
    w,f,b=shape(t)
    x=(w+(30-w)*ease((t-236)/10)*ease(a/1.65))*sin(a)
    y=mix(f,b,(1-cos(a))*.5)
    h=t-ease((t-173)/80)*(1-cos(a))*(15-8*max(0,cos(a))) - 3.2*ease((t-228)/19)*sin(a)**2
    if a<1.57:
        y+=relief(x,t)*ease((1.57-a)/.45)
    return x,y,h
def skull(g,n):
    ts=[54,57,61,65,71,77,83,89,95,101,107,112,116,119,121]
    ts+=[*range(123,170)]+[170+.5*i for i in range(103)]+[222,223,224,226,228,230,232,234,236,238,240,241,242,243,244,245,245.4]
    lines=[[mask(t,pi*k/(4*n)) for k in range(4*n+1)] for t in ts]
    ids=g.surface(lines,loop=False)
    g.faces.append(ids[0])
    prev=ids[-1]
    for m,t,w,f,b,lift in [(4*n,245.7,29,717,794,13),(2*n,244,28,726,796,10),(n,242.5,28,733,798,7.5),(n,242.6,28.4,738,799,5)]:
        new=g.line([((w-4*max(0,cos(k*pi/m)))*sin(k*pi/m),mix(f,b,(1-cos(k*pi/m))*.5),t-lift*(1-cos(k*pi/m))-2*sin(k*pi/m)**2) for k in range(m+1)])
        if len(prev)==len(new):g.join(prev,new,False)
        else:
            for j in range(m):
                a,b,d=prev[2*j:2*j+3]
                g.faces.extend([(a,b,new[j]),(b,d,new[j+1],new[j])])
        prev=new
    return prev

def ear():
    # Helix and concha are one folded auricular shell with a closed back.
    cen=V((67.5,781,178))
    tangent=V((.74,.673,0))
    N=V((.673,-.74,0))
    def p(u,v,d):return cen+tangent*(u-.21*v)+V((0,0,v))+N*d
    rings=[]
    for r,h in [(.045,-11),(.58,-10),(.89,-7),(1,-2),(1.02,2),(.95,7.4),(.84,9.5),(.73,9.2),(.64,5.7),(.55,3),(.49,4),(.42,5.4),(.36,4),(.24,-.4),(.13,-2.5),(.02,-2.9)]:
        line=[]
        for a in angles(48):
            u=21*r*sin(a)*(1+.11*cos(a))
            v=-26*r*cos(a)
            d=h+ga((v-17)/8)*ga(u/12)*5*max(0,1-abs(r-.61)*2.4)
            if h>=-3:d+=3*ga((u+10)/6)*ga((v-4)/6)
            line.append(p(u,v,d))
        rings.append(line)
    surface('Ear | helix • antihelix • concha',rings,caps=True,mirror=True,pivot=cen)
    pipe('Ear | tragus',[(*p(-12,-6,6),1),(*p(-10,0,7),4),(*p(-9,4,6),3.8),(*p(-11,9,5),1)],mirror=True,ref=N)

def details():
    group('02 | Face • ears & eyes')
    ear()
    oval('Eye | blank sclera',(23,718,155),(16,16,16),n=40,mirror=True)
    lines=[]
    for r,bulge in [(.95,-1),(1,.55),(1.09,1.45),(1.19,1.5),(1.34,.9),(1.51,.1),(1.68,-2.6)]:
        line=[]
        for a in angles(48):
            u=sin(a)
            dx=u*12*r
            t=155-(7.4 if cos(a)>0 else 6.3)*cos(a)*(.78+.22*cos(a)**2)*r-u*1.1
            depth=sqrt(max(0,16**2-dx**2-(t-155)**2))
            x=29+dx*.91
            y=718+.414*dx-.91*depth
            d=mask(t,math.asin(x/shape(t)[0]))[1]
            ys=718-sqrt(max(0,16**2-(x-23)**2-(t-155)**2))
            k=ease((r-1)/.44)
            yy=mix(min(ys,d),d,k)-bulge
            if r>1 and ys<d and (x-23)**2+(t-155)**2<16**2: yy=min(yy,ys-.6)
            line.append((x,yy,t))
        lines.append(line)
    surface('Lids | palpebral rim',lines,mirror=True,thick=1.2)
    brow=[]
    for x,t,w in [(8,130,1.1),(11,127.6,4.2),(18,126,4.8),(30,125,4.6),(39,126,3.8),(46,130,2.4),(49,134,1)]:
        y=mask(t,math.asin(x/shape(t)[0]))[1]
        brow.append((x,y-1,t,w,w*.83))
    pipe('Brow | tapered arch',brow,n=12,mirror=True)
