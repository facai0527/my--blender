"""Read only. Inspect the actual evaluated rest build before setting up armatures."""
import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
from collections import Counter
def world(o):
    a=np.empty(3*len(o.data.vertices),np.float32)
    o.data.vertices.foreach_get('co',a)
    m=np.array(o.matrix_world)
    return ((a.reshape(-1,3)@m[:3,:3].T+m[:3,3])*[980,980,-980]+[0,766,1003])
if __name__=='__main__':
    print('SOURCE',bpy.data.filepath,sc.unit_settings.system,sc.unit_settings.scale_length)
    dg=bpy.context.evaluated_depsgraph_get()
    for c in bpy.data.collections:
        print(c.name,len(c.objects))
        if c.name.startswith(('00','03a','03b')):continue
        for o in c.objects:
            if o.type!='MESH':continue
            p=world(o.evaluated_get(dg))
            print(o.name,len(o.data.vertices),len(p),','.join(m.type[:3] for m in o.modifiers),p.min(0).round().astype(int),p.max(0).round().astype(int))
            if o.name.startswith('Anatomy'):
                print('keys',[(k.name,k.value) for k in o.data.shape_keys.key_blocks])
                print('polys',Counter(len(f.vertices) for f in o.data.polygons),'groups',[g.name for g in o.vertex_groups])
                for t in (240,260,279,304,325,350,390,422,451,490,532,555,566,579,598,620,640,665,735,757,865,920,958,985):
                    q=p[(abs(p[:,2]-t)<2.6)&(p[:,0]>0)]
                    q=q[np.argsort(q[:,0])]
                    print(t,[(a[:,:2].min(0).round().astype(int).tolist(),a[:,:2].max(0).round().astype(int).tolist()) for a in np.split(q,np.flatnonzero(np.diff(q[:,0])>6)+1) if len(a)])
    print('coords',Counter((a.name,getattr(a.object,'name',None),tuple(s.name for s in a.outputs if s.is_linked)) for m in bpy.data.materials if m.node_tree for a in m.node_tree.nodes if a.type=='TEX_COORD'))
    print('keys',len(bpy.data.shape_keys),'rigs',len(bpy.data.armatures),'actions',len(bpy.data.actions))
