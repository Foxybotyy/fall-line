"""Build and validate all light channels serially with one low-priority worker."""
import ctypes,os,sys,gc
if os.name=="nt":
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
    ctypes.windll.kernel32.SetProcessAffinityMask(ctypes.c_void_p(-1),1)
from time import perf_counter
import numpy as np
import cloud_mass as mass
import cloud_volume as v
import cloud_volume_masscheck as check
import cloud_volume_preflight as pre
if __name__=='__main__':
    profiles={}
    for key in (sys.argv[1:] or mass.SHAPES):
        t=perf_counter()
        path,m=mass.bake(key)
        print(key,path.name,m,flush=True)
        grids,h=v._vdb().readAll(str(path))
        assert {g.name for g in grids}=={'density','dome_flux','sun_flux'}
        for g in grids:
            assert g.activeVoxelCount()==m['active']
            assert g.gridClass==v._vdb().GridClass.FOG_VOLUME
            lo,hi=g.evalActiveVoxelBoundingBox()
            assert min(lo)>0 and max(np.array(hi)-m['shape'])<-1, (key,lo,hi)
            print(g.name,g.evalMinMax(),(lo,hi),flush=True)
        del g,grids
        profiles[key]=check.run(key,'cached')
        print('checked',key,'time',round(perf_counter()-t,2),'peak MB',pre.measure(),flush=True)
        gc.collect()
    if len(profiles)==4:
        for f in profiles['crest']:
            T=1.
            E=0.
            for key in ('crest','ridges','offshore'):
                trans,h,lum=profiles[key][f]
                E+=T*lum
                T*=trans
            print('release',f, 'clear lower/mid/upper',np.rint(T.reshape((3,-1)).mean(1)*100).astype(int),
                  'L',np.round(np.percentile(E[T<.21],[5,50,95]),2),flush=True)

