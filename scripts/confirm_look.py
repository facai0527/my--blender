"""Deliverable readback and remaining low-sample previews."""
from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
assert sc['pass_lookdev']=='92' and Path(bpy.data.filepath).name=='09_material_preview.blend'
runpy.run_path(str(Path(__file__).with_name('audit_finish.py')))
setup()
preview('front right45 right back display left45',h=1040,s=8)
preview('hair denim shoes fold knuckles',d=698,s=8)
