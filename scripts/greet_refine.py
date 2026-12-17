"""Only the garment-side armpit clearance is changed. The 90 degree stress
pose is applied in memory AFTER saving, never carried over into any action."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_poses import *
from rig_skin import verify
from mathutils.bvhtree import BVHTree
def get(prefix):
    return next(o for o in parts() if o.name.startswith(prefix))
def vertices(o,dg):
    eo=o.evaluated_get(dg)
    p=np.empty(len(eo.data.vertices)*3,np.float32)
    eo.data.vertices.foreach_get('co',p)
    return p.reshape(-1,3)+np.array(eo.matrix_world.translation)
def rest_array(o,dg):
    at=o.evaluated_get(dg).data.attributes[REST].data
    a=np.empty(len(at)*3,np.float32);at.foreach_get('vector',a)
    return a.reshape(-1,3)
def joint_rays():
    dg=bpy.context.evaluated_depsgraph_get()
    o=body();p=vertices(o,dg)
    x,y,t=(rest_array(o,dg)*[980,980,-980]+[0,766,1003]).T
    test=np.flatnonzero((abs(x)>68)&(abs(x)<126)&(t>316)&(t<392))
    obs=[get(k) for k in ('Sleeve | bent','Jacket | open','Knit | V slit','Cuff | split')]
    def raymesh(objs):
        vs=[];fs=[];n=0
        for ob in objs:
            vs.append(vertices(ob,dg))
            fs.extend([[i+n for i in f.vertices] for f in ob.evaluated_get(dg).data.polygons])
            n+=len(vs[-1])
        return BVHTree.FromPolygons(np.concatenate(vs),fs)
    cloth=raymesh(obs);skin=raymesh([o])
    hits=[]
    for j in test:
        q=Vector(p[j])
        for a in range(16):
            d=Vector((math.sin(a*pi/8),math.cos(a*pi/8),0))
            if cloth.ray_cast(q,d,.68)[0] is None and (skin.ray_cast(q+d*.68,-d)[3] or 1)>.6798:
                if abs(d.x)>.95:continue
                hits.append((int(x[j]),int(y[j]),int(t[j])))
                break
    print('Axilla stress',len(test),len(hits),hits[:10],flush=True)
def fix():
    o=body();p=pts(o)
    x,y,t=p.T
    k=G((x-89)/14)*G((y-775)/33)*G((t-351)/23)
    d=np.column_stack((k*4.35,k*(778-y)*.30,-k*4.7))
    delta_key(o,'19 | Axilla • garment allowance',d)
    o.active_shape_key_index=o.data.shape_keys.key_blocks.find('Smile | cheek + corner')
    update()
if __name__=='__main__':
    assert Path(bpy.data.filepath).stem=='17_character_rig' and not bpy.data.actions
    pose(2);joint_rays();reset()
    fix()
    verify()
    archive('greeting_fit_'+tag,True)
    pose(2);joint_rays()
    for s,xx in (('R',-106),('L',106)):
        camera('Notch '+s,0,xx,770,322,185)
        shot('Notch '+s,348,348,5,'pit'+s)
    reset()
    for view in ('front','right','right45'):shot(view,236,472,3,view)
