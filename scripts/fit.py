"""Read-back: evaluate displaced seams and test cloth coverage from orthogonal rays."""
import bpy,numpy as np
from mathutils import Vector
from collections import Counter
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
for o in sc.objects:
    if o.type!='MESH' or not o.users_collection[0].name.startswith('04'):continue
    ob=o.evaluated_get(dg)
    M=np.asarray(ob.matrix_world)
    v=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get('co',v)
    p=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*[980,980,-980]+[0,766,1003]
    co=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',co)
    q=(co.reshape(-1,3)@M[:3,:3].T+M[:3,3])*[980,980,-980]+[0,766,1003]
    excess=round(max(q[:,2].min()-p[:,2].min(),p[:,2].max()-q[:,2].max()),2)
    if excess>4:print('Large offset',o.name,excess)
for name,ax,side in [('front',1,1),('back',1,-1),('side',0,-1)]:
    print(name)
    hits=Counter()
    cross=[]
    for t in range(251,1002,3):
        for i in range(-220 if not ax else 0,224,3):
            p=Vector([i/980,i/980,(1003-t)/980])
            p[ax]=-side
            d=Vector((0,0,0))
            d[ax]=side
            hit,pt,n,idx,o,m=sc.ray_cast(dg,p,d)
            if hit:
                if o.name.startswith('Anatomy') and t>290 and not (539<t<659 and (i>164 or not ax)):
                    cross.append((i,t))
                if abs(i)<=1 and ax and t>647:
                    hits[o.name]+=1
    print('Body breakthrough',len(cross),cross[:8],cross[-8:],'Center hits',hits)
