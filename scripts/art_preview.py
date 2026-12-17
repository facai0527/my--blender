"""Sage • low-cost dailies. Save neutral and run the expression test only in memory."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from art_light import *
from art_forms import find

def contact():
    # Very slight downward tilt for presentation D only. Check | front stays 0°.
    o=bpy.data.objects['Test | D']
    target=Vector((0,0,.5))
    a=math.radians(3.1)
    o.location=target+Vector((0,-2*math.cos(a),2*math.sin(a)))
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    m=bpy.data.materials['Studio • shadow paper']
    g=Graph(m)
    ambient=next(n for n in g.nodes if n.type=='AMBIENT_OCCLUSION')
    tc=g.node('TexCoord','Seamless coordinates')
    tc.location=(-1500,120)
    k=g.node('VectorMath','Painted paper falloff')
    k.location=(-1210,120);k.operation='DISTANCE'
    put(tc.outputs['Window'],k.inputs[0]);put((.62,.48,0.),k.inputs[1])
    blend=g.ramp('Match backdrop',k.outputs['Value'],.08,.82,('cfd4af','a4b392'))
    blend.node.color_ramp.interpolation='LINEAR'
    blend.node.location=(-900,120)
    put(blend,ambient.inputs['Color'])
    put(.135,ambient.inputs['Distance'])
def prepare():
    contact()
    sc.render.resolution_x=688;sc.render.resolution_y=860
    sc.camera=bpy.data.objects['Test | E']
    sc.cycles.samples=14
    sc.render.resolution_percentage=100
    sc['Guide']='Sage | rest pose. Test cameras A 9:10, B/C 1:1, D 1:2, E 4:5. No compositor.'
    sc['preview']='A–D neutral; E 85 mm, Smile 0.64. Saved at neutral. Render presets: scripts/art_preview.py'
    sc['style']='Polymer clay | cool edge on sage paper. Look only; no rig or animation.'
    sc['review_cameras']='Test | bust fixed -6 degree match; Check | front, right, back true ortho.'
    smile().value=0
    bpy.ops.object.select_all(action='DESELECT')
    face=find('Anatomy')
    face.select_set(True)
    bpy.context.view_layer.objects.active=face
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active
                v.overlay.show_overlays=False
                v.region_3d.view_perspective='CAMERA'
                v.camera=sc.camera
                v.region_3d.view_camera_zoom=14
                v.shading.color_type='MATERIAL'
    # Don't direct a later F12 to any of the approved check images.
    sc.render.filepath='//../renders/'+tag+'/working_'
    dest=root/'models'/'14_character_preview.blend'
    assert not dest.exists()
    sc['pass_lookdev']=tag
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
def dailies():
    smile().value=0
    shot('A',684,760,13)
    shot('B',624,624,11)
    shot('C',624,624,11)
    shot('D',504,1008,10)
    smile().value=.64
    shot('E',688,860,14)
    smile().value=0
    preview('bust',d=698,s=10)
    preview('front right back',h=800,s=6)
    preview('denim face',d=534,s=8)
    camera('smile',0,0,777,153,292)
    smile().value=1
    shot('smile',534,534,10)
    smile().value=0
if __name__=='__main__':
    assert Path(bpy.data.filepath).stem.startswith('fit_')
    prepare()
    dailies()
