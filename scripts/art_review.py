"""Read-only inventory of the actual approved source; never save into it."""
import bpy
sc=bpy.context.scene
print('SOURCE',bpy.data.filepath,sc.get('pass_lookdev'))
for c in bpy.data.collections: print(c.name,len(c.objects))
for o in sc.objects:
    if o.name.startswith(('Shades','Anatomy','Ear','Lids','Brow','Test | bust','Hair |')) or o.type=='LIGHT':
        print(o.name,o.type,tuple(o.matrix_world.translation),[(m.name,m.type) for m in o.modifiers])
        if o.type=='MESH':
            print('mesh',len(o.data.vertices),[b.name for b in o.data.shape_keys.key_blocks] if o.data.shape_keys else '-',o.active_material.name)
for m in bpy.data.materials:
    if m.name[:2] in ('01','02','05','08','10'):print(m.name,[(n.type,n.label) for n in m.node_tree.nodes])
