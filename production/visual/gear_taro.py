import bpy as b
from cloud_world import curves,seq
def upgrade(s):
 import cloud_taro
 for name in cloud_taro.REPLACE:
  o=s.objects[name]
  if curves(o):
   assert all(fc.data_path.startswith('hide_') and fc.range()[0]>=1080. for fc in curves(o))
   o.animation_data_clear()
   o.hide_render=False;o.hide_viewport=False
 cloud_taro.upgrade(s)
 for name in cloud_taro.REPLACE:
  o=s.objects[name]
  for p in ('hide_render','hide_viewport'):
   seq(o,p,[(1080.32,False),(1080.48,True)])
 s.frame_set(1)
