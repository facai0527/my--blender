import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_base import *
o=body()
def coords(a,k):
    b=np.empty(len(a.data.vertices)*3,np.float32)
    a.data.shape_keys.key_blocks[k].data.foreach_get('co',b)
    return b.reshape(-1,3)*[980,980,-980]
p=pts(o)
for k in o.data.shape_keys.key_blocks[1:]:p+=k.value*(coords(o,k.name)-coords(o,'Basis'))
for i in (4902,6063,18318):
    print(i,p[i:i+32:2].round(2))
for i in (18189,18318,18447):
    print('norm',i,[list(a.vertices) for a in o.data.polygons if i in a.vertices])
for k in ['Vermilion','Smile line','Blush','11 • Hand pressureL','Wax | translucency']:
    a=o.data.attributes[k]
    print(k,a.data_type,a.domain,[(j,round(a.data[j].value,3) if a.data_type=='FLOAT' else list(a.data[j].vector)) for j in (18060,18318,18330,18335,18447)])
print('smile',(coords(o,'Smile | cheek + corner')-coords(o,'Basis'))[18318:18350:3].round(2))
for name in ('Brow','Lids','Eye'):
    a=next(b for b in parts() if b.name.startswith(name))
    print(name,pts(a)[::len(pts(a))//12].round(2),a.location)
    for m in a.modifiers:
        if m.type=='MIRROR':print(m.mirror_object,m.use_clip,m.merge_threshold)
print([(a.name,a.type,a.domain) for a in []])
print('mods',[(m.name,m.node_group.name if m.type=='NODES' else m.type) for m in o.modifiers])
print('parent',o.parent.name, 'mirror',o.modifiers[0].merge_threshold)
