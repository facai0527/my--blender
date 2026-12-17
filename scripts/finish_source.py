"""Inspect the approved scene and create the protected source snapshot only."""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
source=root/'models/05_complete_gray_model.blend'
assert Path(bpy.data.filepath).resolve()==source.resolve()
print('Source',scene.get('work_pass'),scene.render.engine,scene.render.resolution_x,scene.view_settings.view_transform)
for o in scene.objects:
    if o.type=='MESH':
        if 'lock_id' in o and o['lock_id'] not in (3,12,140):continue
        print(o.name,len(o.data.vertices),tuple(round(q,3) for q in o.location),[m.type for m in o.modifiers])
    else:print(o.name,o.type,tuple(round(q,4) for q in o.location),getattr(o.data,'ortho_scale',''))
snapshot=root/'versions/06_source_05.blend'
if not snapshot.exists():
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(snapshot),copy=True,compress=True)
