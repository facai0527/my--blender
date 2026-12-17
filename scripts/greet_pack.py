"""Finish the two actions. Include constant space switches for portability."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from greet_action import *
def pack():
    assert not sc.timeline_markers[0].camera
    a=rig().animation_data.action
    assert a.name=='ACT_Greeting'
    assert not any('CHECK ONLY' in a.name for a in bpy.data.actions)
    for s,h in SIDES:
        for t in (1,120):
            for target in ('Foot','Hand'):
                b=pb('IK-'+target+s)
                b.keyframe_insert('["IK"]',frame=t,group=b.name)
                for prop in ('location','rotation_quaternion'):b.keyframe_insert(prop,frame=t,group=b.name)
            b=pb('Pole-Knee'+s);b.keyframe_insert('location',frame=t,group=b.name)
    sc.frame_set(1);update();sc.cycles.samples=4;sc.cycles.use_animated_seed=False
    archive('continuous_'+tag,True)
    stepped()
    validate()
    archive('held_'+tag,True)
def validate():
    for holder,post in [(rig(),''),(body().data.shape_keys,'_Smile')]:
        a=bpy.data.actions['ACT_Greeting'+post]
        b=holder.animation_data.action
        assert b.name=='ACT_Greeting_StopMotion'+post and b!=a
        animated={(c.data_path,c.array_index):c for c in curves(a)}
        held={(c.data_path,c.array_index):c for c in curves(b)}
        assert animated.keys()==held.keys()
        diff=0
        for key,c in held.items():
            assert len(c.keyframe_points)==60
            assert all(k.interpolation=='CONSTANT' for k in c.keyframe_points)
            for i in range(1,121):
                diff=max(diff,abs(c.evaluate(i)-animated[key].evaluate(i-(i+1)%2)))
        print('Verified',b.name,len(held),'curves; 120 frames; maximum error',diff,flush=True)
        assert diff<.000001
    print('Active slots',[(x.animation_data.action_slot.name_display,x.animation_data.action.name) for x in (rig(),body().data.shape_keys)])
def review():
    validate()
    for f in (1,2,67,68,87,88,119,120):
        sc.frame_set(f)
        shot('Greeting | Full',720,900,4,'g_%04d'%f)
    for f in (1,53,61,67,81,97,115):
        sc.frame_set(f)
        shot('Greeting | Half',432,540,5,'h%03d'%f)
if __name__=='__main__':
    if 'check' in argv:review()
    else:pack()
