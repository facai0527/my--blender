"""Blendable control-cage sculpt and left/right corrections. Coordinates in drawing units."""
from lookdev import *
def mixed(o):
    p=pts(o)
    q=p.copy()
    if o.data.shape_keys is not None:
        for k in list(o.data.shape_keys.key_blocks)[1:]:
            a=np.empty(p.size,np.float32)
            k.data.foreach_get('co',a)
            q+=k.value*((a.reshape(-1,3)+np.array(o.matrix_world.translation))*[980,980,-980]+[0,766,1003]-p)
    return q
def lateral(o,title,fn):
    assert o.modifiers[0].type=='MIRROR', o.name
    for idx,h in enumerate((-1,1)):
        x,y,t=mixed(o).T
        v=fn(h,x,y,t)
        attr(o,title+'LR'[idx],np.column_stack(v)/[980,980,-980])
    src=next(g for g in bpy.data.node_groups if g.name.startswith('Press | Sleeve'))
    g=src.copy();g.name=title+' • '+o.name
    for n in g.nodes:
        if n.label=='Mirror plane in object space':
            n.inputs[1].default_value=-o.matrix_world.translation.x
        if n.bl_idname=='GeometryNodeInputNamedAttribute':
            n.inputs['Name'].default_value=title+n.inputs['Name'].default_value[-1]
    mod=o.modifiers.new(title,'NODES');mod.node_group=g
    o.modifiers.move(len(o.modifiers)-1,1)
def find(prefix):
    return next(o for o in sc.objects if o.name.startswith(prefix))
def smile():
    return find('Anatomy').data.shape_keys.key_blocks['Smile | cheek + corner']
