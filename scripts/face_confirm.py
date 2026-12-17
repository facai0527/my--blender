"""Render a sample of the reopened release with no transient mesh caching.
Record extrema for the actual evaluated deformation across the shot.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from face_library import *
def check():
    assert Path(bpy.data.filepath).stem=='25_expression_test'
    economy()
    a=body()
    dg=bpy.context.evaluated_depsgraph_get()
    props=a.data.shape_keys.key_blocks
    count=set();max_drift=0
    for i in range(1,193):
        sc.frame_set(i)
        ev=a.evaluated_get(dg).data
        count.add(len(ev.vertices))
        v=ev.attributes['ME_Rest_m'].data
        vec=np.empty(len(v)*3,np.float32);v.foreach_get('vector',vec)
        if i==1:base=vec.copy()
        max_drift=max(max_drift,float(np.abs(vec-base).max()))
        assert np.isfinite(vec).all()
        if i in (1,30,58,86,116,155,192):
            print('Frame',i,'vertices',len(ev.vertices),'delta',max_drift,'jaw',props['Jaw_Open'].value,flush=True)
            drivers()
            snap('check%03d'%i,'Face',320,352,3)
    print('Finished',count,'maximum rest drift (m)',max_drift,flush=True)
    assert count=={210212} and max_drift<.000001
if __name__=='__main__':check()
