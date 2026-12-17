"""Publish under fresh paths; separate output directories for each timeline.
Compare actual evaluated pose matrices and smile after re-opening on disk.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from greet_pack import *

files={'20':('continuous_210','20_greeting_animation'),
       '21':('held_210','21_stopmotion_animation')}

def release():
    stem,filename=files[tag]
    assert Path(bpy.data.filepath)==root/'versions'/(stem+'.blend')
    assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,120,24,1.)
    assert sc.camera.name=='Greeting | Full' and not sc.camera.animation_data
    assert not bpy.data.objects['Greeting | Half'].animation_data
    assert all(not marker.camera for marker in sc.timeline_markers)
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(720,900,100)
    if tag=='21':
        validate()
    else:
        assert rig().animation_data.action.name=='ACT_Greeting'
        assert body().data.shape_keys.animation_data.action.name=='ACT_Greeting_Smile'
    sc.frame_set(1)
    sc.render.use_overwrite=False
    archive(filename)

def readback():
    def open_file(path):
        bpy.ops.wm.open_mainfile(filepath=str(root/path),use_scripts=False)
        s=bpy.context.scene
        obj=bpy.data.objects[RIG]
        keys=next(o for o in s.objects if o.name.startswith('Anatomy')).data.shape_keys
        assert '19 | Axilla • garment allowance' in keys.key_blocks
        assert keys.key_blocks['19 | Axilla • garment allowance'].value>.99
        assert not any('CHECK ONLY' in a.name for a in bpy.data.actions)
        print(path,s.render.filepath, len(obj.pose.bones),'bones',len(obj.animation_data.drivers),'drivers',flush=True)
        return s,obj,keys
    def run(path):
        s,obj,keys=open_file(path)
        print('Active',obj.animation_data.action.name,keys.animation_data.action.name,
              s.camera.name,s.camera.data.lens,bpy.data.objects['Greeting | Half'].data.lens,flush=True)
        data=[]
        for f in range(1,121):
            s.frame_set(f)
            mat=np.asarray([np.array(b.matrix) for b in obj.pose.bones]).ravel()
            data.append(np.append(mat,keys.key_blocks['Smile | cheek + corner'].value))
        return np.array(data)
    s,obj,keys=open_file('models/19_rig_refinement.blend')
    assert not bpy.data.actions
    del s,obj,keys
    src=run('versions/greeting_201.blend')
    a=run('models/20_greeting_animation.blend')
    b=run('models/21_stopmotion_animation.blend')
    assert np.isfinite(a).all() and np.isfinite(b).all()
    for label,p,q in [('render source vs continuous',src,a),('odd exposures',a[::2],b[::2]),('two-frame holds',b[::2],b[1::2])]:
        print(label,'max pose matrix element error',np.max(abs(p[:,:-1]-q[:,:-1])),
              'max smile error',np.max(abs(p[:,-1]-q[:,-1])),flush=True)
        assert np.max(abs(p-q))<1e-5
    print('unique poses',len(np.unique(a,axis=0)),len(np.unique(b,axis=0)),flush=True)
if __name__=='__main__':
    if 'verify' in argv:readback()
    else:release()
