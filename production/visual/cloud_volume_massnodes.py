"""Check the four clouds and both levels of the no-GPU material graph."""
import sys
import time
import cloud_volume_nodetest as mocks
import cloud_mass as mass
from unittest.mock import patch
from pathlib import Path

def replace(a,b):
    # Blender's verify_limits=True replaces the single incoming link.
    b.source=None
    original(a,b)

if __name__=='__main__':
    original=mocks.link
    for detailed in (True,False):
        bpy,sc,linked=mocks.factory()
        sc.frame_current=1379
        overrides={} if detailed else {k:dict(detail=0)for k in mass.SHAPES}
        with patch.dict(sys.modules,{'bpy':bpy}),patch.object(mocks,'link',replace):
            t=time.perf_counter()
            clouds=mass.install(sc,sc.collection,overrides=overrides)
            assert len(linked)==len(clouds)==4
            assert clouds[0].hide_render and sum(o.hide_render for o in clouds)==1
            assert all(not o.visible_shadow for o in clouds)
            b=0
            for obj in clouds:
                b+=Path(obj.data.filepath).stat().st_size
                mocks.check_graph(obj)
                mat=obj.data.materials[0]
                assert mat.name.startswith('Cumulus')
                items={n.name:n for n in mat.node_tree.nodes}
                assert ('Cloud edge relief' in items)==detailed
                assert items['Direct light'].inputs[0].default_value[0]>1.
                assert items['Skylight'].inputs[0].default_value[2]>.9
            print('total',b,'time',round(time.perf_counter()-t,3))

