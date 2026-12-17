"""Check all 120 deformed frames, not just control samples or thumbnails."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from greet_action import *
from greet_refine import get,vertices,rest_array,REST
from mathutils.bvhtree import BVHTree
def scan():
    sc.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    def xyz(o):return vertices(o,dg)
    def rest(o):return rest_array(o,dg)
    def pred(b,q):
        m=np.array(pb(b).matrix@pb(b).bone.matrix_local.inverted())
        return q@m[:3,:3].T+m[:3,3]
    def projection(label):
        obj=bpy.data.objects['Greeting | '+label]
        return np.array(obj.calc_matrix_camera(dg,x=720,y=900)@obj.matrix_world.inverted())
    def xy(p,m):
        q=p@m[:,:3].T+m[:,3]
        return .5+.5*q[:,:2]/q[:,3:4]
    def tris(pieces):
        fs=[];k=0
        for o in pieces:
            m=o.evaluated_get(dg).data
            fs.extend([[i+k for i in poly.vertices] for poly in m.polygons]);k+=len(m.vertices)
        return fs
    skin=body();sleeve=get('Sleeve | bent');sole=get('Shoe | layered')
    jacket=get('Jacket | open')
    obs=[get(s) for s in ('Shades | acetate','Fringe | crown hook','Fringe | comma','Ear | helix','Shades | convex','Brow |','Sleeve | bent','Jacket | open','Shoe | layered','Jeans | continuous','Shoe | flat lace')]
    anchored=[o for o in obs if REST in o.evaluated_get(dg).data.attributes]
    original={o:rest(o).copy() for o in anchored}
    # Smoked glass has no texture coordinates (pure optical shader).
    inv=np.array(pb('Head').bone.matrix_local@pb('Head').matrix.inverted())
    for o in obs[:6]:
        if o not in original:original[o]=xyz(o)@inv[:3,:3].T+inv[:3,3]
    base=rest(skin).copy()
    px=base*[980,980,-980]+[0,766,1003]
    x,y,t=px.T
    test=np.flatnonzero((t>333)&(t<914)&((abs(x)<122)|(t<538)))[::5]
    axilla=np.flatnonzero((abs(x)>68)&(abs(x)<126)&(t>316)&(t<392))
    test=np.union1d(test,axilla)
    hand=(x<-160)&(t>562)
    restelb=(x<-100)&(abs(t-437-.36*(x+141))<4)
    fore=(x<-110)&(t>400)&(t<533)
    static=t>255
    solids=[jacket,sleeve,get('Jeans | continuous'),get('Knit | V slit'),get('Cuff | split')]
    fabric=tris(solids);sf=tris([skin])
    rays=[Vector((math.sin(a*pi/4),math.cos(a*pi/4),0)) for a in range(8)]
    full=projection('Full');half=projection('Half')
    refshoes=xyz(sole);testfeet=refshoes[:,2]<.003
    metrics=[];directions=[];paths=[];reports=[];looks=[]
    def radius(p):
        return np.sqrt(np.mean(np.sum((p-p.mean(0))**2,axis=1)))
    print('Frames 1..120, exposure probes',len(test),'of which armpit',len(axilla),'elbow samples',restelb.sum(),'foot samples',testfeet.sum(),flush=True)
    for f in range(1,121):
        sc.frame_set(f)
        p=xyz(skin)
        cache={o:xyz(o) for o in set(obs+solids)}
        ht=max(np.max(np.linalg.norm(cache[o]-pred('Head',original[o]),axis=1)) for o in obs[:6])
        uv=max(np.max(abs(rest(o)-original[o])) for o in anchored)
        uv=max(uv,np.max(abs((rest(skin)-base)[static])))
        drift=np.max(np.linalg.norm(cache[sole][testfeet]-refshoes[testfeet],axis=1))
        bone_err=max(abs(b.length-b.bone.length) for b in rig().pose.bones if b.bone.use_deform)
        miss=max((pb('IK-Foot'+s).head-pb('Foot'+s).head).length for s,h in SIDES)
        assert all(pb('IK-Hand'+s)['IK']==0 and pb('IK-Foot'+s)['IK']==1 for s,h in SIDES)
        # Test rays against real clothing. A ray out through the cuff opening
        # or occluded by the body itself is not an exposed skin patch.
        cover=BVHTree.FromPolygons(np.concatenate([cache[o] for o in solids]),fabric)
        raw=BVHTree.FromPolygons(p,sf)
        holes=[]
        ports=[(pb('Hand'+s).head,pb('Forearm'+s).vector.normalized()) for s,h in SIDES]
        for j,q0 in zip(test,p[test]):
            for dr in rays:
                if cover.ray_cast(q0,dr,.85)[0] is not None:continue
                if (raw.ray_cast(q0+dr*.85,-dr)[3] or 2)<.8498:continue
                wrist,axis=ports[int(x[j]<0)]
                dot=dr.dot(axis)
                if dot>.32:
                    distance=(wrist-Vector(q0)).dot(axis)/dot
                    if distance>0 and (Vector(q0)+distance*dr-wrist).length<.035:continue
                holes.append(j);break
        if holes:reports.append((f,len(holes),px[holes].mean(0).round().astype(int).tolist()))
        # Actual finger positions against torso, as distinct from hand emerging
        # through sleeve opening. Check triangle contact on the free arm.
        if f==1:
            torso_faces=tris([jacket]);arm_faces=tris([sleeve])
        torso=BVHTree.FromPolygons(cache[jacket],torso_faces)
        touches=[j for j in np.flatnonzero(hand)[::15] if (torso.find_nearest(p[j],.001)[0] is not None)]
        if touches:looks.append((f,len(touches)))
        bounds=xy(np.concatenate([p[hand],cache[sole][::6],cache[obs[1]][::12],cache[sleeve][::8],p[(x>160)&(t>562)]]),full)
        hs=xy(p[hand],half)
        margin=min(np.min(bounds),1-np.max(bounds))
        err=min(hs[:,0].min(),1-hs[:,1].max())
        metrics.append((ht*1000,uv*1e6,drift*1000,bone_err*1000,miss*1000,margin,err,radius(p[restelb])*1000))
        directions.append([tuple(pb(n).matrix.to_quaternion()) for n in ('Clavicle.R','UpperArm.R','Forearm.R','Hand.R','Head','Index2.R','Little3.R')])
        paths.append([tuple(pb(n).tail) for n in ('UpperArm.R','Forearm.R','Hand.R','Middle3.R')])
        if f%20==0:print('Checked',f,'leak frames so far',len(reports),flush=True)
    a=np.array(metrics);p=np.array(paths);d=np.array(directions)
    turns=np.degrees(2*np.arccos(np.minimum(1,np.abs(np.sum(d[1:]*d[:-1],axis=-1))/np.linalg.norm(d[1:],axis=-1)/np.linalg.norm(d[:-1],axis=-1))))
    step=np.linalg.norm(np.diff(p,axis=0),axis=-1)*1000
    print('max | head mm, anchor um, sole mm, length mm, IK mm',a[:,:5].max(0))
    print('min | full, half, at',a[:,5:7].min(0),a[:,5:7].argmin(0)+1,'radius min/max',a[:,7].min(),a[:,7].max())
    print('turn degrees',turns.max(0).round(2),'on',turns.argmax(0)+2,'step mm',step.max(0).round(2),'on',step.argmax(0)+2)
    print('wave tip X',[(i,round(1000*p[i-1,3,0],1)) for i in (60,61,67,73,81,87,88)])
    print('exposed samples',len(reports),reports[:15],'right fingers near jacket',looks[:22])
if __name__=='__main__':scan()
