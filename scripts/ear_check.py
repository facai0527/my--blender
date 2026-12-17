from mathutils import Vector
import bpy
dg=bpy.context.evaluated_depsgraph_get()
for side in [-1,1]:
    for t in range(153,199,4):
        names=set()
        for x in range(60,87,2):
            hit,pos,n,i,o,m=bpy.context.scene.ray_cast(dg,Vector((side*x/980,-1,(1003-t)/980)),(0,1,0))
            if hit and 'Ear' not in o.name:names.add(o.name)
        print(side,t,names)
