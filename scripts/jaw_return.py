"""Raking-light correction: relax the single under-ear transition, keep the silhouette pinned."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lookdev import *
assert sc['pass_lookdev']=='91'
o=next(x for x in sc.objects if x.name.startswith('Anatomy |'))
k=o.data.shape_keys.key_blocks[1]
co=np.empty(len(k.data)*3,np.float32)
k.data.foreach_get('co',co)
xyz=(co.reshape(-1,3)+np.array(o.matrix_world.translation))*[980,980,-980]+[0,766,1003]
x,y,t=xyz.T
patch=(y>706)&(y<810)&(t>192)&(t<270)&(x>8)
X,Y,T=xyz[patch].T
offset=np.zeros_like(xyz)
zone=smooth((y-719)/28)*smooth((802-y)/18)*smooth((x-13)/10)*G((t-(225-.245*(y-761)))/10.5)
# Local least-squares side profile. Blend through the return to remove the
# curvature break that showed up as a narrow line under the warm key.
for j in np.flatnonzero(zone>.006):
    a=(Y-y[j])/10
    b=(T-t[j])/8.4
    weight=G(a)*G(b)
    A=np.column_stack([np.ones(len(X)),a,b])
    fit=np.linalg.solve(A.T@(A*weight[:,None])+np.eye(3)*1e-6,A.T@(weight*X))
    offset[j,0]=np.clip(fit[0]-x[j],-3,3)*zone[j]
print('Return max delta',np.abs(offset).max())
delta_key(o,'09 | Under-ear return',offset)
save('09_studio_'+tag,True)
preview('profile face head45 bust',d=698,s=8)
