"""Read the local reference only. Pixel coordinates start at the top left."""
import bpy, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for o in bpy.context.scene.objects:
    print(o.name, o.type, tuple(o.location), tuple(o.rotation_euler), o.empty_display_size, getattr(o.data,'name',''))
for im in bpy.data.images:
    print(im.name, bool(im.packed_file), im.filepath)
im=bpy.data.images.load(str(next((root/'reference').glob('*.png'))),check_existing=False)
w,h=im.size
print('Image',w,h)
a=np.empty(w*h*4,np.float32)
im.pixels.foreach_get(a)
rgb=a.reshape(h,w,4)[::-1,:,:3]*255.
for y in [23,30,60,90,115,130,145,160,175,182,195,205,210,218,228,238,244,250,265,280,300,325,350,380,410,435,460,495,525,550,562,575,600,622,645,656,675,710,750,790,830,867,900,923,945,960,975,990,999,1004]:
    s=[]
    for l,r in ((90,580),(600,920),(950,1450)):
        ix=np.flatnonzero((rgb[y,l:r,1]<216)|(rgb[y,l:r,0]<230))+l
        s.append(' '.join('%d:%d'%(i[0],i[-1]) for i in np.split(ix,np.flatnonzero(np.diff(ix)>3)+1) if len(i)))
    print(y,' | '.join(s))
print('CPU threads:',bpy.context.scene.render.threads)
p=bpy.context.preferences.addons['cycles'].preferences
print('Devices',[(x.name,x.type) for x in p.get_devices_for_type('CUDA')])
