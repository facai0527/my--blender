"""Final, continuous silhouette refinement. Move shells, skin & associated trim together."""
import numpy as np
import bpy

def apply():
    # Calibrated against orthographic pixel differences, no camera changes.
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    for ob in sc.objects:
        if ob.type!='MESH':continue
        data=ob.data
        a=np.empty(len(data.vertices)*3,np.float32)
        data.vertices.foreach_get('co',a)
        view=a.reshape(-1,3)
        # All objects are built at identity rotation and unit scale.
        p=(view+np.asarray(ob.matrix_world.translation))*[980,980,-980]+[0,766,1003]
        x,y,t=p.T
        u=np.abs(x)
        def ramp(v):
            v=np.clip(v,0,1)
            return v*v*(3-2*v)
        def band(*s):
            return np.interp(t,*zip(*s))
        # Apply falloff to the inner edge to preserve the jacket/arm gap.
        low=band((262,55),(302,54),(337,63),(387,78),(435,98),(465,106),(508,126),(566,144))
        ext=band((262,100),(302,115),(337,146),(387,165),(435,181),(465,190),(508,205),(566,217))
        reduction=band((267,0),(291,1),(304,5),(324,13.4),(351,15),(382,15.6),(418,13.7),
            (440,14.1),(465,11.6),(497,8.9),(528,6.7),(552,6.1),(572,3.7),(604,0))
        dx=-reduction*np.clip((u-low)/(ext-low),0,1.10)
        dx+=band((194,0),(206,.9),(220,3.2),(229,2.8),(239,1.2),(246,0))*ramp(u/42)
        dx+=band((243,0),(251,6.6),(268,5),(280,4.5),(299,0))*ramp((u-26)/17)
        # Knee, calf and loose trouser opening. Do not modify shoes or hands.
        dx-=band((638,0),(676,4.9),(710,5.6),(753,4.1),(790,4.3),(833,5.5),
                 (863,6.9),(881,4.5),(899,3.3),(923,2.9),(947,0))*ramp((u-53)/45)*(1-ramp((u-126)/35))
        depth=band((255,0),(266,.05),(281,.19),(299,.164),(325,.123),(350,.083),(385,.079),
                     (414,.05),(445,.028),(477,.008),(509,0))
        dy=-(y-777)*depth
        dy-=(y-762)*band((636,0),(690,.042),(752,.031),(811,0))*(1-ramp((u-126)/35))
        view[:,0]+=np.sign(x)*dx/980
        view[:,1]+=dy/980
        data.vertices.foreach_set('co',a)
        data.update()
