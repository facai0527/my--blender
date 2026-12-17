"""Twelve portrait poses + nine editable phoneme tests. Render from active stage."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from face_controls import *
POSES=[
 ('自然平静',{}),
 ('温柔微笑',dict(Smile=.68,Cheek_Raise=.23,Eye_Squint=.21,Brow_Inner_Up=.22)),
 ('开心大笑',dict(Smile=.94,Jaw_Open=.79,Lip_Lift=.56,Mouth_Wide=.46,Cheek_Raise=.78,Eye_Squint=.89,Brow_Up_L=.42,Brow_Up_R=.27)),
 ('惊讶',dict(Brow_Up_L=.74,Brow_Up_R=.69,Eye_Wide=1,Jaw_Open=.87,Mouth_Round=.96,Mouth_Pucker=.31)),
 ('生气',dict(Brow_Down_L=1,Brow_Down_R=1,Eye_Squint=.53,Frown_L=.68,Frown_R=.73,Mouth_Close=.72,Cheek_Puff=.47)),
 ('难过',dict(Brow_Inner_Up=1,Frown_L=.97,Frown_R=.95,Eye_Squint=.36,Mouth_Pucker=.22,Jaw_Open=.045)),
 ('疑惑',dict(Brow_Up_R=.92,Brow_Down_L=.61,Mouth_Pucker=.36,Jaw_Open=.11,Frown_R=.53,Eye_Squint=.35)),
 ('尴尬',dict(Brow_Inner_Up=.87,Brow_Up_L=.45,Smile_R=.75,Smile_L=.18,Mouth_Wide=.71,Lip_Lift=.53,Lip_Drop=.41,Cheek_Raise=.28)),
 ('得意挑眉',dict(Brow_Up_L=.96,Brow_Down_R=.38,Smile_L=.95,Cheek_Raise=.34,Eye_Squint=.29)),
 ('咬牙紧张',dict(Brow_Down_L=.72,Brow_Down_R=.94,Lip_Lift=.98,Lip_Drop=.9,Frown_L=.53,Frown_R=.24,Mouth_Wide=.81,Cheek_Raise=.47)),
 ('调皮坏笑',dict(Brow_Down_L=.55,Brow_Up_R=.54,Smile_R=1,Smile_L=.43,Jaw_Open=.19,Lip_Lift=.64,Mouth_Wide=.52,Blink_R=1,Cheek_Raise=.56)),
 ('认真思考',dict(Brow_Down_L=.85,Brow_Down_R=.51,Mouth_Pucker=.68,Frown_R=.69,Frown_L=.19,Cheek_Puff=.40,Eye_Squint=.54))]
def values(i):
    return POSES[i-1][1] if i<=12 else {VISES[i-13]:1}
def library():
    c=board();sc.frame_start=1;sc.frame_end=21
    for i,n in enumerate([p[0] for p in POSES]+VISES,1):
        sc.timeline_markers.new('%02d • '%i+n,frame=i)
        for k in CONTROLS+VISES:c[k]=float(values(i).get(k,0))
        for k in CONTROLS+VISES:c.keyframe_insert(prop(k),frame=i,group='Visemes' if k in VISES else 'Expression')
    act=c.animation_data.action;act.name='LIB | Expressions • 12 + 9'
    for l in act.layers:
        for strip in l.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='CONSTANT'
    sc.frame_set(1);bpy.context.view_layer.update()
def test():
    slides=[('neutral',{}),('smileL',{'Smile_L':1,'Brow_Up_L':1}),('AA',{'AA':1}),('laugh',values(3)),('angry',values(5)),('OH',{'OH':1}),('FV',{'FV':1}),('L',{'L':1})]
    for n,v0 in slides:
        set_face(v0)
        snap(n,'Face',332,360,4)
    shades(False)
    for n,pose in [('base',{}),('wink',dict(Blink_L=1,Brow_Up_R=.7)),('both',dict(Blink_R=1,Blink_L=1)),('wide',dict(Eye_Wide=1)),('squint',dict(Eye_Squint=1))]:
        set_face(pose);snap(n,'Eyes',404,248,4)
def economy():
    sc.render.use_simplify=True
    sc.render.simplify_subdivision_render=1;sc.render.simplify_subdivision=1
    sc.render.use_persistent_data=True
    for o in parts():
        if max((o.matrix_world@Vector(co)).z for co in o.bound_box)<.61:
            o.hide_render=True;o.hide_viewport=True
    bpy.context.view_layer.update()
def render_all():
    economy()
    for i in (4,3,16,11,17,10,20,19,15,14,18,13,1,2,5,6,7,8,9,12,21):
        if 'target' in argv and i not in (16,17,19):continue
        sc.frame_set(i)
        if i<=12:snap('e%02d'%i,'Face',372,402,5)
        else:snap(VISES[i-13],'Lips',364,254,6)
    for i in (3,4,10,16,19,20):
        if 'target' in argv and i not in (16,19):continue
        sc.frame_set(i)
        for c in ('Three','Side'):snap(c+str(i),c,300,322,4)
    if 'target' in argv:
        shades(False)
        for i in (1,3,4,11):
            sc.frame_set(i);snap('Eyes'+str(i),'Eyes',404,248,4)
if __name__=='__main__':
    if 'readback' in argv:
        assert Path(bpy.data.filepath).stem=='24_expression_library'
        assert len(sc.timeline_markers)==21
        drivers();render_all()
        sys.exit(0)
    build();drivers()
    archive('controls_'+tag,True)
    if 'test' in argv:test()
    else:
        library();archive('library_'+tag,True);render_all()
