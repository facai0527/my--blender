"""Read-only inventory of the two requested sources; do not link the test action."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_poses import *
for stem in ('17_character_rig','18_pose_test'):
    path=root/'models'/(stem+'.blend')
    if Path(bpy.data.filepath)!=path:bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    scene=bpy.context.scene;a=rig()
    print('SOURCE',bpy.data.filepath,scene.frame_range if hasattr(scene,'frame_range') else scene.frame_end)
    print('RIG',len(a.pose.bones),'drivers',len(a.animation_data.drivers),
        [(b.name,b['IK']) for b in a.pose.bones if 'IK' in b],sum(b.name.startswith(('CTRL-Thumb','CTRL-Index','CTRL-Middle','CTRL-Ring','CTRL-Little')) for b in a.pose.bones))
    skin=next(o for o in scene.objects if o.name.startswith('Anatomy'))
    print('FACE',[(b.name,b.value) for b in skin.data.shape_keys.key_blocks])
    print('ACTIONS',[x.name for x in bpy.data.actions],[(m.name,m.frame) for m in scene.timeline_markers])
    for prefix in ('Anatomy','Sleeve | bent','Shoulder | armscye','Jacket | open','Cuff | split'):
        o=next(o for o in scene.objects if o.name.startswith(prefix))
        print(prefix,len(o.vertex_groups),[m.type for m in o.modifiers])
    if stem.startswith('18'):
        for i in (2,4,10):
            scene.frame_set(i)
            print(i,[(n,tuple(round(v,3) for v in pb(n).head)) for n in ('Clavicle.R','UpperArm.R','Forearm.R','Hand.R','Middle3.R')])
    else:
        print('CYCLES',scene.cycles.device,scene.cycles.samples,scene.render.engine,scene.view_settings.view_transform)
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.refresh_devices()
        print('DEVICES',[(d.name,d.type) for d in prefs.devices])
