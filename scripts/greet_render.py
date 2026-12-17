"""CPU dailies at delivery dimensions. Unmodified lights and procedural surfaces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from greet_action import *
assert sc.render.fps==24 and sc.frame_start==1 and sc.frame_end==120
assert rig().animation_data.action.name.startswith('ACT_Greeting')
sc.camera=bpy.data.objects['Greeting | Full']
sc.render.resolution_x=720;sc.render.resolution_y=900;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=12
sc.render.use_persistent_data=True
sc.render.use_overwrite=False
sc.cycles.use_animated_seed=False;sc.cycles.samples=4;sc.cycles.use_denoising=True
sc.render.filepath=str(out/'g_')
if 'pairs' in argv:
    for f in (1,2,67,68,87,88,119,120):
        sc.frame_set(f)
        shot('Greeting | Full',720,900,4,'g_%04d'%f)
else:
    if 'subset' in argv:sc.frame_end=int(argv[2])
    bpy.ops.render.render(animation=True)
