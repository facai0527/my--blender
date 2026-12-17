"""Read-only audit before any oral surgery."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
from collections import Counter
o=body();p=pts(o)
print('body',o.name,o.matrix_world, len(p),len(o.data.polygons),list(o.data.attributes.keys()),list(o.vertex_groups.keys()))
print('keys',[(k.name,k.value,k.relative_key.name) for k in o.data.shape_keys.key_blocks])
print('mats',[(m.name) for m in o.data.materials])
print('mods',[(m.name,m.type,getattr(m,'levels',''),getattr(m,'render_levels',''),getattr(m,'use_mirror_vertex_groups','')) for m in o.modifiers])
print('objects near face')
for a in parts():
    w=pts(a)
    if w[:,2].min()<250 and not ('Fringe' in a.name or 'Hair' in a.name):
        print(a.name,len(w),w.min(0).round(1),w.max(0).round(1),list(a.data.materials.keys()),[m.type for m in a.modifiers],list(a.data.shape_keys.key_blocks.keys()) if a.data.shape_keys else '-')
print('mouth data')
x,y,t=p.T
ids=np.flatnonzero((x<32)&(y<723)&(t>190)&(t<228))
print(len(ids),ids[:12],ids[-12:])
for k in np.flatnonzero((x<.1)&(y<740)&(t>130)&(t<245)):
    if t[k]<180 and k%3:continue
    print(k,p[k].round(3), [(g.group,round(g.weight,2)) for g in o.data.vertices[k].groups][:3])
print('rig',len(rig().pose.bones),len(bpy.data.materials),sc.render.engine,sc.cycles.device)
print('cameras',[(b.name,b.data.lens) for b in sc.objects if b.type=='CAMERA'])
for i in ('20_greeting_animation','21_stopmotion_animation'):
    bpy.ops.wm.open_mainfile(filepath=str(root/'models'/(i+'.blend')),use_scripts=False)
    print(i,[a.name for a in bpy.data.actions],bpy.context.scene.frame_end,[(a.name,a.data.lens) for a in bpy.context.scene.objects if a.type=='CAMERA' and a.name.startswith('Greeting')])
