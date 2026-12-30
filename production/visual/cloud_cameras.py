"""Geometry for the final two exterior cameras. Times are one-based Blender frames."""
from math import sin,cos,exp,pi,radians as rad,degrees,atan
from mathutils import Quaternion,Vector as V,Euler
from cloud_route import pose,state,spl
settings={30:(1081,1140,'Into cloud',.392,68,.024,11),
          31:(1141,1224,'Lost horizon',.352,74,.021,14),
          32:(1225,1344,'Still with me?',.286,112,.0162,22),
          33:(1345,1440,'Daylight',.417,67,.023,11)}
def vec(table,f):
 return V([spl([(a[0],a[i])for a in table],f)for i in range(1,4)])
def camera(f,shot):
 p,q=pose(f)
 t=(f-1081)/24.
 if shot==30:
  d=vec([(1076,-23.22,-8.61,5.56),(1081,-21.96,-9.24,5.84),
         (1096,-15.67,-11.25,5.87),(1110,-12.98,-12.46,4.93),(1122,-12.85,-11.21,3.33),
         (1134,-14.98,-7.84,1.88),(1145,-17.56,-5.61,1.12)],f)
  roll=spl([(1075,-3.),(1081,-2.97),(1096,-6.67),(1109,-8.13),(1121,-4.6),(1133,1.34),(1145,6.54)],f)
  zoom=spl([(1075,35.5),(1081,35.),(1105,32.5),(1124,32.6),(1136,31.1),(1145,30.)],f)
  # Aim a little ahead of the airframe. The spotter's aircraft feels the turbulence later than 09.
  rx=spl([(1079,.491),(1100,.436),(1110,.43),(1123,.47),(1144,.535)],f)
  ry=spl([(1079,.55),(1097,.55),(1109,.541),(1120,.512),(1134,.475),(1144,.457)],f)
  jit=.026+.039*exp(-((f-1113)/8.4)**2)+.111*exp(-((f-1135)/7.)**2)
 else:
  d=vec([(1338,-19.18,-24.14,6.84),(1345,-18.19,-27.79,6.47),(1361,-13.,-33.4,6.24),
         (1381,-6.84,-39.55,5.76),(1400,.47,-46.85,5.07),(1424,10.56,-58.09,4.86),
         (1444,18.61,-69.57,5.86)],f)
  roll=spl([(1335,5.37),(1345,4.79),(1363,2.58),(1394,.29),(1410,-.35),(1445,0.)],f)
  zoom=spl([(1334,39.5),(1346,40.62),(1366,41.95),(1392,42.13),(1414,41.42),(1445,39.)],f)
  rx=spl([(1337,.50),(1345,.48),(1364,.418),(1392,.336),(1412,.325),(1447,.397)],f)
  ry=spl([(1338,.63),(1345,.578),(1364,.47),(1383,.419),(1415,.41),(1448,.428)],f)
  jit=.009+.037*exp(-((f-1347)/11.8)**2)
 center=p+q@V((.13,0,.58))
 a=p+d
 axis=(center-a).normalized().to_track_quat('-Z','Y')
 # Flatter horizon in the final wide. Use real tilt and offset, never an image pan.
 base=axis@Quaternion((0,0,1),rad(roll))
 v1=(.5-rx)*36./zoom
 v2=(ry-.5)*15.075/zoom
 aim=base@V((v1,v2,-1.)).normalized()
 cam=aim.to_track_quat('-Z','Y')@Quaternion((0,0,1),rad(roll))
 angle=(rad(jit*(sin(9.7*t)+.57*cos(21.3*t))),rad(jit*(.65*cos(t*7.91)+.46*sin(31*t))),rad(jit*(1.2*cos(t*13)+.51*sin(t*24.1))))
 cam=cam@Euler(angle,'XYZ').to_quaternion()
 return a,cam,(center-a).length,zoom
def build(s,col,shot):
 import bpy as b
 start,end,name,sh,samples,th,mn=settings[shot]
 data=b.data.cameras.new(name+'   /   Scope')
 data.sensor_fit='HORIZONTAL';data.sensor_width=36.;data.clip_start=.11;data.clip_end=35000
 data.dof.use_dof=True;data.dof.aperture_fstop=5.91 if shot==30 else 7.41
 data.dof.aperture_blades=9;data.dof.aperture_ratio=1.22
 c=b.data.objects.new('%02d   /   %s'%(shot,name),data);col.objects.link(c)
 c['Rig']='chase' if shot==30 else 'jet';c.rotation_mode='QUATERNION'
 prev=None
 for f in range(start-3,end+4):
  origin,r,d,mm=camera(f,shot)
  if prev is not None and r.dot(prev)<0:r.negate()
  prev=r
  c.location=origin;c.rotation_quaternion=r
  c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
  data.lens=mm;data.keyframe_insert('lens',frame=f)
  data.dof.focus_distance=d;data.dof.keyframe_insert('focus_distance',frame=f)
 return c

