"""Review builds stay in versions/. Production exports are promoted only after review."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_skin import skin,verify
from rig_poses import *
assert Path(bpy.data.filepath).stem=='15_skeleton'
skin();verify();archive('skin_'+tag,True)
init();reset();verify()
mode('POSE')
sc.camera=bpy.data.objects['Test | D']
sc.render.resolution_x=448;sc.render.resolution_y=896
sc['rig_guide']='Root / COG • cyan L, coral R • IK-Hand/Foot property IK=0 FK; 1 IK. See docs.'
archive('ctrl_'+tag,True)
animate()
sc['rig_guide']='Stepped pose checks. Frame 0 rest, 1–10 exercise cards, 11 reverse head. Use 17 for animation.'
archive('test_'+tag,True)
for i in range(1,12):one(i,'large' in argv)
inserts()
