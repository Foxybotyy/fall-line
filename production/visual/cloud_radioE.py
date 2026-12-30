"""Flight dialogue take 1. A caught laugh, breath recovery, then a single, connected question."""
import sys,bpy as b,math
from pathlib import Path
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from math import exp
import cloud_face as face
import cloud_face_timing as perf
from cloud_world import curves
def pin(x,h,w):return exp(-((x-h)/w)**2)
# Envelope times measured on the unprocessed dialogue. The second movement is
# the inhale. Labiodentals start just ahead of the transition into the vowel.
CONTACT=(
 (1235,.148,.05,.009, 0,.003,0,0),
 (1237,.258,.05,.104, 0,.15,0,0),
 (1239.5,.639,.049,.249,0,.234,0,0),
 (1241.6,.553,.042,.19,0,.133,0,0),
 (1244,.274,.044,.16,0,.105,0,0),
 (1248,.119,.039,.145,0,.064,0,0),
 (1251,.155,.051,.056,0,.055,0,0),
 (1254,.323,.085,.039,0,.13,0,0),
 (1256.5,.490,.079,.064,0,.173,0,0),
 (1259,.399,.103,.045,0,.116,0,0),
 (1263,.217,.081,.031,0,.072,0,0),
 (1266,.132,.041,.056,0,.033,0,0),
 (1267,.151,.104,.029,0,.021,0,0),
 (1268.6,.247,.452,.006,0,.060,0,0),
 (1269.7,.317,.549,.003,0,.107,0,0),
 (1271.4,.668,.144,.021,0,.328,.107,0),
 (1272.7,.532,.156,.023,0,.212,.664,0),
 (1273.6,.359,.394,.015,0,.169,.322,0),
 (1274.9,.414,.066,.416,0,.34,.033,0),
 (1276.1,.198,.001,.508,0,.401,0,0),
 (1277,.157,.002,.329,.192,.317,0,0),
 (1278,.189,.009,.197,.863,.232,.23,0),
 (1279,.365,.003,.186,.242,.255,.919,0),
 (1280.4,.724,.005,.263,0,.308,.125,0),
 (1281.6,.502,.000,.524,0,.387,0,.038),
 (1282.7,.340,.000,.276,0,.293,0,.834),
 (1284,.366,.000,.494,0,.366,0,.362),
 (1285.5,.228,.000,.519,0,.394,0,0),
 (1286.4,.162,.081,.264,0,.352,.154,0),
 (1287.3,.319,.261,.041,0,.244,.892,0),
 (1289.5,.554,.623,.006,0,.196,.071,0),
 (1291.3,.461,.735,.003,0,.175,0,0),
 (1293.1,.326,.817,.013,0,.129,0,0),
 (1295.6,.252,.528,.036,0,.092,0,0),
 (1299,.143,.112,.094,0,.078,0,0),
 (1304,.110,.039,.057,0,.023,0,0),
 (1308,.090,.021,.023,0,.002,0,0))
def radio(f):
 d=perf.controls(f)
 if f<=1234 or f>=1309:return d
 weight=min(1.,(f-1234)/3.,(1309-f)/4.)
 jaw=d['Hinge']
 for name,x in zip(('Hinge','Funnel','Spread','Bite','Lift','Ridge','Blade'),perf.sample(CONTACT,f)):
  d[name]+=weight*(x-d[name])
 # Her smile starts on the catch, before the words. A short nod on the laugh
 # is followed by a breath lifting the shoulder into the restraint.
 d['Pitch']+=.61*pin(f,1240.8,2.6)-.263*pin(f,1258.5,3.3)+.086*(jaw-d['Hinge'])
 d['Narrow']+=.052*pin(f,1244.7,5.24)+.056*pin(f,1278,6.4)
 d['Wry']+=.178*pin(f,1242.7,5.51)+.109*pin(f,1264,9.72)+.132*pin(f,1299,8.62)
 d['Arch']+=.157*pin(f,1267,4.32)
 d['Z']+=-.797*pin(f,1241.15,2.77)+.519*pin(f,1258,4.6)
 d['Breath']=min(1.01,d['Breath']*.93+.172*pin(f,1238.,1.85)-.165*pin(f,1243,2.64)+.243*pin(f,1258.25,3.769))
 return d
def upgrade(s):
 objects={o.name[len(face.LABEL):]:o for o in s.objects if o.name.startswith(face.LABEL)}
 camera=next(m.camera for m in s.timeline_markers if m.frame==1225)
 original=face.controls;original_samples=face.SAMPLES
 try:
  face.controls=radio;face.SAMPLES=range(1234,1310)
  face._perform(objects,camera,[])
 finally:
  face.controls=original;face.SAMPLES=original_samples
 # Replace the previous source in this copy, yet leave the archive intact.
 strip=next(x for x in s.sequence_editor.strips if x.type=='SOUND')
 assert strip.frame_start==1 and strip.frame_final_end==1441
 new=b.data.sounds.load(str(root/'cloudRadio'/'ReceiverE.wav'),check_existing=True)
 new.name='Fall Line   /   Mix B   /   07 return channel'
 old=strip.sound;strip.sound=new
 if not old.users:b.data.sounds.remove(old)
 strip.name='Fall Line   /   Mix B   /   On the radio'
 assert strip.frame_final_end==1441
 print('Dialogue take 1',len(objects),'shot objects',strip.frame_final_end,flush=True)
 for f in (1239,1257,1269,1272,1278,1280,1283,1292,1304):
  s.frame_set(f)
  d=radio(f)
  target=[o for o in objects.values() if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.key_blocks.get('Hinge')]
  assert len(target)>=2
  assert all(abs(o.data.shape_keys.key_blocks['Hinge'].value-d['Hinge'])<.00012 for o in target)
  print('Dialogue check',f,*[round(d[k],3)for k in ('Hinge','Bite','Funnel')],flush=True)
 s.frame_set(1)
