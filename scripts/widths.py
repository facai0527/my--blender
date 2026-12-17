"""Measure rendered silhouettes at the final 1:1 resolution, without inner gaps."""
import bpy,numpy as np
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def pixels(file):
    im=bpy.data.images.load(str(file),check_existing=False)
    w,h=im.size
    a=np.empty((h*w*4),np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,:3]*255
ref=pixels(next((base/'reference').glob('*.png')))
for key,center,radius in [('front',331,244),('right',766,140),('back',1205,244)]:
    pic=pixels(base/'renders'/bpy.context.scene['work_pass']/(key+'.png'))
    if pic.shape[:2]!=(1040,520):continue
    diff=[]
    for t in [60,90,115,130,160,175,205,218,250,280,300,325,350,380,410,435,460,495,525,550,575,600,622,645,675,710,750,790,830,867,900,923]:
        line=ref[t,center-radius:center+radius,:]
        a=np.flatnonzero((line[:,1]<216)|(line[:,0]<230))
        b=np.flatnonzero(pic[t+7,:,0]<(pic[0,0,0]-5))
        if len(a) and len(b):
            src=int(a[-1]-a[0]+1)
            dst=int(b[-1]-b[0]+1)
            diff.append((t,src,dst))
    print('Exterior spans',key,diff)
    errors=[abs(a-b) for _,a,b in diff]
    print('Median, Mean, Max width differences in px',np.median(errors),round(float(np.mean(errors)),2),np.max(errors))
