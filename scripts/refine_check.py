import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
assert sc['pass_lookdev']=='60'
for o in sc.objects:
    if o.name.startswith('Anatomy |'):
        k=o.data.shape_keys.key_blocks[1]
        xyz=np.empty(len(k.data)*3,np.float32)
        k.data.foreach_get('co',xyz)
        q=xyz.reshape(-1,3)
        x,y,t=((q+np.array(o.matrix_world.translation))*[980,980,-980]+[0,766,1003]).T
        # Resolve an overly square transition at the widest point of the jaw.
        q[:,0]-=1.29*G((t-220)/7)*smooth(x/38)*smooth((804-y)/55)/980
        q[:,1]+=smooth((730-y)/30)*(1.16*G(x/10)*G((t-180)/6)-.85*G(x/9)*G((t-172)/6))/980
        k.data.foreach_set('co',xyz)
    if o.name=='Crown stroke | 09':
        k=o.data.shape_keys.key_blocks[1]
        for v in k.data:
            v.co.y+=.004
            v.co.x-=.002
    if o.name.startswith(('Jeans | continuous','Jeans | outseam','Jeans | seam cord')):
        x,y,t=pts(o).T
        for s in ('L','R'):
            at=o.data.attributes['Press_'+s]
            a=np.empty(len(x)*3,np.float32)
            at.data.foreach_get('vector',a)
            a.reshape(-1,3)[:]*=(1-.28*G((t-890)/30))[:,None]
            at.data.foreach_set('vector',a)
        o.data.update()
setup()
save('06_refined_61',True)
preview('face profile front right back right45',h=828,d=620,s=5)
