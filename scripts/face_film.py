"""Eight seconds of live control animation. 24 fps, no shot changes or camera motion."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from face_library import *
from greet_action import rotations,curves
def film():
    assert not board().animation_data and not bpy.data.actions
    sc.frame_start=1;sc.frame_end=192;sc.render.fps=24;sc.render.fps_base=1
    sc.render.resolution_x=320;sc.render.resolution_y=352
    sc.render.resolution_percentage=100;sc.cycles.samples=3
    sc.render.filepath='//../renders/25/face_'
    for f,n in [(1,'自然'),(30,'挑眉'),(58,'惊讶'),(86,'微笑'),(116,'大笑'),(155,'尴尬'),(190,'自然')]:
        sc.timeline_markers.new(n,frame=f)
    c=board()
    # Anticipation, change of thought, recoil, a second breath of laughter, recovery.
    def scaled(i,amount=1,**overrides):
        return {**{k:v*amount for k,v in values(i).items()},**overrides}
    phases=[(1,{}),(12,{'Smile':.045}),(18,dict(Brow_Down_R=.25,Brow_Down_L=.18,Mouth_Close=.16)),
        (29,scaled(9,.9,Smile_L=.37)),(37,scaled(9,.85,Smile_L=.33)),
        (43,dict(Brow_Up_L=.69,Brow_Down_R=.16,Mouth_Pucker=.23,Jaw_Open=.08)),
        (55,scaled(4)),(62,scaled(4,.86)),(68,scaled(4,.68)),
        (77,dict(Brow_Inner_Up=.25,Smile=.27,Jaw_Open=.07,Eye_Squint=.13)),
        (87,scaled(2,1.12)),(96,scaled(2,.94)),(102,scaled(2,1.2,Mouth_Close=.23)),
        (114,scaled(3)),(120,scaled(3,.91,Jaw_Open=.52)),(127,scaled(3,.98,Jaw_Open=.77)),
        (134,scaled(3,.8,Jaw_Open=.41)),(142,dict(Smile=.39,Eye_Squint=.3,Mouth_Close=.27,Brow_Inner_Up=.26)),
        (154,scaled(8)),(162,scaled(8,.94)),(169,scaled(8,.6,Lip_Lift=.13,Lip_Drop=.09)),
        (181,dict(Smile=.17,Brow_Inner_Up=.08)),(190,{}),(192,{})]
    for label in CONTROLS:
        if label.startswith('Blink'):continue
        if not any(d.get(label) for f,d in phases):continue
        for i,(f,d) in enumerate(phases):
            lag=0
            if i not in (0,len(phases)-1) and f<188:
                if label.startswith('Brow'):lag=-2
                elif label in ('Jaw_Open','Lip_Drop','Mouth_Round'):lag=1
                elif label in ('Cheek_Raise','Cheek_Puff'):lag=2
                elif label=='Smile_L':lag=1
            c[label]=float(min(1.,d.get(label,0)))
            c.keyframe_insert(prop(label),frame=f+lag,group='01 | Expression')
    for label in ['Blink_R','Blink_L']:
        for frame in (18,73,139,175):
            for dt,k in [(-3,0),(0,1),(1,.92),(5,0)]:
                c[label]=float(k)
                c.keyframe_insert(prop(label),frame=frame+dt+(label=='Blink_R'),group='02 | Blinks')
    rotations('Head',[(1,0,0,-2),(11,.38,-.71,-1.4),(18,2,0,0),(30,-2.6,-5.6,4),(39,-1,-4,3.4),
        (45,1.1,-1.8,2),(54,-5.4,.9,-1),(61,-3.7,.72,-.52),(68,-3,.48,-.48),
        (75,2.8,1,0),(88,-.42,3.8,-1.8),(98,.43,3,-2.4),(104,3,1,-2),
        (114,-5.6,-2.24,2.1),(121,-1.55,-1,1.2),(127,-3.34,-1.1,1.1),
        (138,2.6,.7,0),(146,1,2.4,-3.2),(155,3.1,5.2,-6.2),(165,2,4,-4.4),
        (176,3,-.84,1.1),(185,-.63,-.54,.32),(192,0,0,0)])
    rotations('Neck',[(1,0,0,0),(21,.84,0,-.5),(35,-1,-.94,1.1),(57,-2.2,0,0),
        (78,1.2,.7,.26),(93,-.46,.86,-.8),(106,1.36,.26,-.5),(117,-1.9,-.41,.7),
        (125,-.1,-.64,.5),(130,-.75,-.6,.31),(143,1,.52,0),(159,.63,.8,-1.5),(183,-.22,-.31,.5),(192,0,0,0)])
    rotations('Chest',[(1,0,0,0),(20,.44,-.24,0),(34,-.12,-.33,.61),(58,-1,.1,.17),(84,.2,.4,-.28),
        (103,.43,.18,-.53),(117,-1.1,-.14,.45),(124,.16,-.1,.19),(132,-.31,0,.3),(154,.78,.38,-1),(179,.41,.15,.04),(192,0,0,0)])
    for o,n in [(rig(),'ACT | Reaction • head and breath'),(c,'ACT | Reaction • clay expression')]:
        act=o.animation_data.action;act.name=n
        for fc in curves(act):
            for k in fc.keyframe_points:
                k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
            fc.update()
    sc.frame_set(1);drivers();select_board()
    archive('reaction_'+tag,True)
def render():
    economy()
    sc.render.use_overwrite=False
    sc.render.filepath=str(out/'f_')
    sc.render.use_persistent_data=True
    sc.cycles.samples=3
    if 'lite' in argv:
        sc.render.resolution_x=280;sc.render.resolution_y=308;sc.cycles.samples=2
    # No source objects are removed. Skip only off-camera wardrobe during preview.
    if hasattr(sc.cycles,'denoising_use_gpu'):sc.cycles.denoising_use_gpu=False
    if 'fast' in argv:
        sc.frame_set(1);bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        frozen=[];detailed=[];count=0
        for o in parts():
            if o.hide_render:continue
            ev=o.evaluated_get(dg);nv=len(ev.data.vertices)
            count+=nv;detailed.append((nv,o.name))
            # Rigid single-bone accessories can cache the original evaluated
            # surface in the transient render process. No caches are saved.
            if o.name.startswith(('Anatomy','Brow |','Lids |','Tongue','Gum','Teeth')):continue
            if min((o.matrix_world@Vector(co)).z for co in o.bound_box)<.738:continue
            if 'Head' not in o.vertex_groups:continue
            if any(g.weight>.00001 and o.vertex_groups[g.group].name!='Head' and o.vertex_groups[g.group].name in rig().data.bones for p in o.data.vertices for g in p.groups):continue
            cache=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
            frozen.append((o,cache,o.matrix_world.copy()))
        print('Preview meshes',count,'max',sorted(detailed,reverse=True)[:6],len(frozen),'rigid surfaces',flush=True)
        for o,cache,orig in frozen:
            o.modifiers.clear();o.data=cache
            o.parent=rig();o.parent_type='BONE';o.parent_bone='Head'
            o.matrix_parent_inverse=Matrix.Identity(4)
        bpy.context.view_layer.update()
        for o,cache,orig in frozen:o.matrix_world=orig
        bpy.context.view_layer.update()
        assert all((o.matrix_world.translation-orig.translation).length<.00001 for o,cache,orig in frozen)
        sc.render.threads_mode='FIXED';sc.render.threads=5
    import time
    def stamp(*args):print('frame stamp',time.monotonic(),sc.frame_current,flush=True)
    bpy.app.handlers.render_write.append(stamp)
    if 'range' in argv:
        i=argv.index('range');sc.frame_start=int(argv[i+1]);sc.frame_end=int(argv[i+2])
    bpy.ops.render.render(animation=True)
if __name__=='__main__':
    if 'resume' not in argv:film()
    if 'saveonly' not in argv:render()
