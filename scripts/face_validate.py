"""Read-only release checks, including direct evaluation with scripts disabled."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from face_library import *
from greet_action import curves
def keys(ob):return ob.data.shape_keys.key_blocks
def verify_pose(s,ob):
    props=keys(ob)
    print('pose tests')
    for i in (1,3,4,7,10,11,13,14,15,16,17,18,19,20,21):
        s.frame_set(i);drivers()
        assert max(abs(board()[k]-values(i).get(k,0)) for k in CONTROLS+VISES)<.00001
        print(i,'jaw',round(props['Jaw_Open'].value,3),'smile',round(props['Smile | cheek + corner'].value,3),flush=True)
        assert abs(props['Jaw_Open'].value-mix()['Jaw_Open'])<.00001
def probe(s,ob):
    dg=bpy.context.evaluated_depsgraph_get()
    def sample(name):
        o=next(obj for obj in s.objects if obj.name.startswith(name)).evaluated_get(dg)
        a=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get('co',a)
        return a.reshape(-1,3)+np.array(o.matrix_world.translation)
    def anchor():
        o=ob.evaluated_get(dg)
        a=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.attributes['ME_Rest_m'].data.foreach_get('vector',a)
        return a
    set_face({});before=anchor()
    p1=sample('Brow |');p2=sample('Lids |');p3=sample('Anatomy')
    set_face(dict(Brow_Up_L=1,Blink_R=1,Smile_L=1))
    for name,p,h in [('Brow |',p1,1),('Lids |',p2,-1),('Anatomy',p3,1)]:
        q=sample(name);d=np.linalg.norm(q-p,axis=1)*1000
        live,still=d[p[:,0]*h>.015].max(),d[p[:,0]*h<-.015].max()
        print('split',name,live,still,flush=True)
        assert live>2 and still<.015
    set_face(values(3))
    drift=np.max(abs(anchor()-before))
    print('Rest position delta in metres across rest/laugh:',drift,flush=True)
    assert drift<.00001
    set_face(dict(Jaw_Open=1,Mouth_Close=1))
    print('Seal compensation',keys(ob)['Seal | jaw compensation'].value)
    set_face({})
def read():
    for stem in ('22_facial_topology','23_facial_rig','24_expression_library','25_expression_test'):
        if ('correct' in argv or 'anchor' in argv) and stem.startswith('22'):continue
        bpy.ops.wm.open_mainfile(filepath=str(root/'models'/(stem+'.blend')),use_scripts=False)
        s=bpy.context.scene
        ob=next(a for a in s.objects if a.name.startswith('Anatomy'))
        print(stem,len(ob.data.vertices),len(ob.vertex_groups),len(keys(ob)),len(rig().data.bones),s.frame_end,flush=True)
        assert len(rig().data.bones)==126 and len(ob.data.vertices)==26514
        assert all(q in keys(ob) for q in bpy.data.meshes['19 | Archive • uncut body'].shape_keys.key_blocks.keys())
        assert [m.type for m in ob.modifiers if not m.name.startswith('23 |')]==['MIRROR','NODES','SUBSURF','SMOOTH','NODES','ARMATURE']
        assert len([o for o in s.objects if o.name.startswith(('Gum |','Teeth |','Tongue |'))])==5
        if stem.startswith('22'):continue
        if 'anchor' in argv:
            pin_center(ob);rest_side(ob)
            bpy.context.view_layer.update()
            p=root/'versions'/('release_'+stem+'.blend')
            assert not p.exists()
            bpy.context.preferences.filepaths.file_preview_type='NONE'
            s.render.filepath='//../renders/'+stem[:2]+'/pose_'
            s.render.use_overwrite=False
            bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
        if 'correct' in argv:
            pin_center(ob)
            bpy.context.view_layer.update()
            p=root/'versions'/('pinned_'+stem+'.blend')
            assert not p.exists()
            bpy.context.preferences.filepaths.file_preview_type='NONE'
            bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
        drivers()
        if stem.startswith('23'):
            assert not bpy.data.actions
            probe(s,ob)
        if stem.startswith('24'):
            verify_pose(s,ob)
            total=[]
            for i in range(1,22):
                s.frame_set(i)
                total.append(len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices))
            print('Evaluated topology',total,flush=True)
            assert len(set(total))==1
        if stem.startswith('25'):
            assert (s.frame_start,s.frame_end,s.render.fps)==(1,192,24)
            assert len(bpy.data.actions)==2
            for obj in (rig(),board()):
                action=obj.animation_data.action
                channels=curves(action)
                vals=np.array([[c.evaluate(i) for i in range(1,193)] for c in channels])
                assert np.isfinite(vals).all() and all(k.interpolation=='BEZIER' for c in channels for k in c.keyframe_points)
                print('192 frame channel scan',action.name,len(channels),'maximum increment',np.max(abs(np.diff(vals,axis=1))))
            for i in (1,30,58,86,116,155,192):
                s.frame_set(i);drivers()
                print('Film frame',i,'jaw',keys(ob)['Jaw_Open'].value,'left brow',mix()['Brow_Up_L'],flush=True)
            assert max(abs(board()[l]) for l in CONTROLS+VISES)<1.e-5
if __name__=='__main__':read()
