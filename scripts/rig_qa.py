"""Evaluate saved poses in a new process. No frame-buffer based geometry guesses."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_poses import *
from mathutils.bvhtree import BVHTree
def check():
    sc.frame_set(0);update()
    dg=bpy.context.evaluated_depsgraph_get()
    def mesh(o):return o.evaluated_get(dg).data
    def xyz(o):
        m=mesh(o);a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a)
        return a.reshape(-1,3)+np.array(o.matrix_world.translation)
    def rest(o):
        m=mesh(o);a=np.empty(len(m.vertices)*3,np.float32);m.attributes[REST].data.foreach_get('vector',a)
        return a.reshape(-1,3)
    obs=parts()
    def get(p):return next(o for o in obs if o.name.startswith(p))
    selected=[get(s) for s in ['Anatomy','Shades | acetate','Fringe | crown hook','Sleeve | bent','Jacket | open','Shoe | layered','Jeans | continuous','Shoe | flat lace']]
    rest0=[rest(o) for o in selected]
    anatomy=selected[0]
    p=xyz(anatomy)*[980,980,-980]+[0,766,1003]
    x,y,t=p.T
    ids=np.flatnonzero((t>333)&(t<914)&((abs(x)<122)|(t<538)))
    ids=ids[::4]
    solids=[get(k) for k in ('Jacket | open','Sleeve | bent','Jeans | continuous','Knit | V slit','Cuff | split')]
    faces=[];j=0
    skin_faces=[list(f.vertices) for f in mesh(anatomy).polygons]
    for o in solids:
        d=mesh(o)
        faces.extend([[i+j for i in f.vertices] for f in d.polygons]);j+=len(d.vertices)
    dirs=[Vector((math.sin(a*pi/4),math.cos(a*pi/4),0)) for a in range(8)]
    print('Rig',len(rig().data.bones),'shapes',len(bpy.data.shape_keys),'parts',len(obs),'rest coords',len(rest0),'probes',len(ids))
    print('drivers',len(rig().animation_data.drivers),'bad drivers',[f.data_path for f in rig().animation_data.drivers if not f.driver.is_valid])
    def mapped(b,q):
        m=np.array(pb(b).matrix@pb(b).bone.matrix_local.inverted())
        return q@m[:3,:3].T+m[:3,3]
    for k in range(12):
        sc.frame_set(k);update()
        c=max(np.max(abs(rest(o)-r)) for o,r in zip(selected,rest0))
        dif=max(np.max(np.linalg.norm(xyz(o)-mapped('Head',r),axis=1)) for o,r in zip(selected[1:3],rest0[1:3]))
        sole=xyz(selected[5])
        shoes=0
        for h,s in [(1,'.L'),(-1,'.R')]:
            for a1 in (5,7):
                q=rest0[a1];side=q[:,0]*h>0
                shoes=max(shoes,np.max(np.linalg.norm(xyz(selected[a1])[side]-mapped('Foot'+s,q[side]),axis=1)))
        miss=max([0]+[(b.head-pb(b.name[3:]).head).length for b in rig().pose.bones if b.get('IK',0)>.9])
        tree=BVHTree.FromPolygons(np.concatenate([xyz(o) for o in solids]),faces)
        skin=BVHTree.FromPolygons(xyz(anatomy),skin_faces)
        hit=[];through=0
        ports=[(pb('Hand'+s).head,pb('Forearm'+s).vector.normalized()) for s,h in SIDES]
        for ix,pt in zip(ids,xyz(anatomy)[ids]):
            for dr in dirs:
                if tree.ray_cast(pt,dr,.65)[0] is None and (skin.ray_cast(pt+dr*.65,-dr)[3] or 1)>.6498:
                    # A sight line down the intentional open cuff is not a cloth tear.
                    cuff,axis=ports[0 if x[ix]>0 else 1]
                    d=dr.dot(axis)
                    if d>.32:
                        k0=(cuff-Vector(pt)).dot(axis)/d
                        if k0>0 and (Vector(pt)+k0*dr-cuff).length<.035:
                            through+=1
                            continue
                    if len(hit)<2:print('Check skin',p[ix].round().tolist(),(pt*1000).round().tolist(),tuple(round(z,3) for z in dr),'gap mm',round(tree.find_nearest(pt)[3]*1000,2))
                    hit.append(ix);break
        reg=''
        if hit:reg=' '.join(str(a.round().astype(int).tolist()) for a in (p[hit].min(0),p[hit].max(0)))
        length=max(abs(b.length-b.bone.length) for b in rig().pose.bones if b.bone.use_deform)
        print('%s UVum %.3f headmm %.4f shoemm %.4f IKmm %.3f soleMin %.2f boneDelta %.5f cuffRays %d leaks %d'%(names[k],c*1e6,dif*1000,shoes*1000,miss,sole[:,2].min()*1000,length*1000,through,len(hit)),reg,flush=True)
if __name__=='__main__':check()
