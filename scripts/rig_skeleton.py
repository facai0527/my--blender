import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
assert Path(bpy.data.filepath).stem=='14_character_preview'
make_skeleton()
archive('skeleton_'+tag,True)
overlays()
