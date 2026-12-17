"""Continuous motion diagnostics, on the real evaluated skeleton and camera projection."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from greet_action import *
def path_stats(print_series=True):
    dg=bpy.context.evaluated_depsgraph_get()
    a=rig();props=body().data.shape_keys
    print([(o.animation_data.action.name,len(curves(o.animation_data.action)),set(k.interpolation for fc in curves(o.animation_data.action) for k in fc.keyframe_points)) for o in (a,props)])
    def projection(cam):
        obj=bpy.data.objects[cam]
        return np.array(obj.calc_matrix_camera(dg,x=720,y=900)@obj.matrix_world.inverted())
    m=projection('Greeting | Half')
    joint=[];angles=[];fing=[];foot=[];rotations=[];sm=[];head=[]
    observe=['UpperArm.R','Forearm.R','Hand.R','Head','Neck','Shin.L','Shin.R']
    for t in range(1,121):
        sc.frame_set(t)
        joint.append([tuple(pb(b).head) for b in observe[:3]]+[tuple(pb('Middle3.R').tail)])
        sm.append(smile().value)
        poses=[pb(b).matrix.to_quaternion() for b in observe]
        if rotations:angles.append([math.degrees(2*math.acos(min(1,abs(p.dot(q))))) for p,q in zip(poses,rotations[-1])])
        rotations.append(poses)
        head.append((pb('Head').matrix@pb('Head').bone.matrix_local.inverted()).to_euler()[:])
        foot.append([tuple(pb('Foot'+s).head) for s,h in SIDES])
        tips=np.array([tuple(pb(k+'3.R').tail)+(1.,) for k in digits+('Thumb',)])@m.T
        fing.append(np.min(tips[:,0]/tips[:,3]*.5+.5))
        assert all(pb('IK-Hand'+s)['IK']==0 and pb('IK-Foot'+s)['IK']==1 for s,h in SIDES)
    p=np.array(joint)*1000
    d=np.linalg.norm(np.diff(p,axis=0),axis=-1)
    dd=np.linalg.norm(np.diff(p,n=2,axis=0),axis=-1)
    print('max motion mm',d.max(0).round(2),'at',d.argmax(0)+2,'accel',dd.max(0).round(1),'at',dd.argmax(0)+2)
    print('max turn degrees',np.max(angles,axis=0).round(2),'at',np.argmax(angles,axis=0)+2)
    print('leftmost fingertip in half shot',round(min(fing),4),'at',np.argmin(fing)+1,'during waves',min(fing[59:88]),'sole drift mm',np.ptp(foot,axis=0)*1000)
    if print_series:
        print('f tip XYZ mm | step mm | half shot x percent | smile')
        for i in [0,23,30,36,42,*range(46,62),*range(62,88,2),*range(88,107,2),113,119]:
            print(i+1,p[i,-1].round().astype(int),round(d[i-1,-1],1),round(100*fing[i],1),round(sm[i],2))
    print('Head XYZ',[(j+1,np.degrees(head[j]).round(1).tolist()) for j in (0,25,33,40,60,67,80,100,109,113,119)])
    if 'StopMotion' in a.animation_data.action.name:
        print('twos hold delta',np.max(d[::2]),np.max(np.abs(np.diff(sm)[::2])))
if __name__=='__main__':path_stats('quiet' not in argv)
