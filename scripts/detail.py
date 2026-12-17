"""Small orthographic crops for checking the joins independently of the turntable."""
from pathlib import Path
import bpy
from mathutils import Vector
from math import radians,cos,sin
sc=bpy.context.scene
out=Path(__file__).resolve().parents[1]/'renders'/sc['work_pass']
cam=sc.camera
sc.cycles.samples=5
sc.render.resolution_x=sc.render.resolution_y=490
for key,deg,x,y,t,size in [('neckline',20,0,754,335,248),('kicks',40,65,744,946,178),
                            ('hand',65,191,741,583,178),('collar',127,80,780,339,227),('head45',45,0,772,150,277)]:
    a=radians(deg)
    target=Vector((x,y-766,1003-t))/980
    cam.location=target+Vector((sin(a),-cos(a),0))*2
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size/980
    sc.render.filepath=str(out/(key+'.png'))
    bpy.ops.render.render(write_still=True)
