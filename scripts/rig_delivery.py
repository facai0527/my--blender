"""Independent reopening of 16 and 17. Nothing is saved back to the input .blend."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_poses import *
from rig_skin import verify
from collections import Counter
def inspection():
    a=rig()
    assert not bpy.data.actions and len(parts())==205
    assert all(o.modifiers[-1].type=='ARMATURE' and o.modifiers[-1].object==a for o in parts())
    print('Reopened',bpy.data.filepath,'armature mode',a.mode,'actions',len(bpy.data.actions))
    print('Bones',len(a.data.bones),'deform',sum(b.use_deform for b in a.data.bones),'widgets',sum(b.custom_shape!=None for b in a.pose.bones))
    print('Character meshes',len(parts()),'modifiers',Counter(m.type for o in parts() for m in o.modifiers))
    print('Facial keys',[(b.name,b.value) for b in body().data.shape_keys.key_blocks])
    print('Named data collections',[(c.name,c.is_visible) for c in a.data.collections])
    print('Images',[i.name for i in bpy.data.images if i.type=='IMAGE'])
    verify()
    dg=bpy.context.evaluated_depsgraph_get()
    def positions():
        return np.concatenate([world(o.evaluated_get(dg))[::13] for o in parts()])
    p=positions()
    print('Sampled extent m',np.ptp(p,axis=0)/980)
    if len(a.data.bones)>100:
        rootbone=pb('Root')
        place('Root',Vector((.096,-.032,.048)))
        a.update_tag();update()
        print('Global motion max deviation mm',np.max(abs((positions()-p)/[.98,.98,-.98]-[96,-32,48])))
        reset()
        print('After reset max deviation mm',np.max(abs(positions()-p))/.98)
    for cam in ('front','right','right45'):shot(cam,312,624,5,cam)
    if len(a.data.bones)>100:shot('bust',484,484,6,'bust')
if __name__=='__main__':inspection()
