"""Picture and sound cues for the screening guide and the editable Blender file."""
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parent
TITLE='Fall Line'
FPS=24
END=1080
MOVIE='Fall Line - 45s 4K.mp4'
PROJECT='Fall Line - 45s.blend'
MIX='Fall Line - Sound Design.wav'
PROXY='Fall Line - 45s Review.mp4'
GUIDE='Fall Line - Shot Guide.html'
CUES=[
 (16,'The first pass','A low camera swings from the nose to the tail of Rescue 09. The turbine pitch drops as the jet passes.'),
 (56,'Distress beacon','A blue signal rotates into view on the tumbling capsule. Rock breaks away from the span above it.'),
 (94,'Through the visor','The pilot picks up the beacon. Exterior noise recedes to a breath inside the mask.'),
 (118,'The dive','The nose drops below the rim. Keep an eye on the small flash of blue far below the engines.'),
 (166,'Along the wing','A camera on the starboard side looks past the engine as rock peels away from the wall.'),
 (233,'Crossing the fall','From below and ahead, the rolling aircraft threads between falling blocks.'),
 (302,'First attempt','One continuous move keeps the pod and cradle in view. They almost line up, then drift apart.'),
 (331,'Starboard strike','The turbine grazes sandstone. A streak of bare metal remains on the housing after the sparks die out.'),
 (360,'Impact','The pilot flinches at the strike, opens his eyes, and finds the pod again.'),
 (392,'Full thrust','The engine lights up. The camera pulls back as the pilot commits to another dive.'),
 (431,'A second chance','The view drops from high above the jet to one side as Rescue 09 overtakes the falling capsule.'),
 (487,'Matching speed','The pilot steers the tray under the beacon. The two objects settle into the same line of flight.'),
 (546,'Capture','The pod hits the tray at 22.375 seconds. The dampers compress and the two clamps close in sequence.'),
 (573,'Taking the weight','The engines pivot under load. From the front, the aircraft and capsule now move as one.'),
 (611,'The floor rises','Looking down past the tail, the dry riverbed fills the frame. The hull groans as the pilot pulls up.'),
 (640,'Ground effect','The camera skims the wash. The aircraft shadow closes on the belly and grit lifts behind the engines.'),
 (699,'First turn','The camera follows from behind as the loaded jet banks around a spur.'),
 (723,'Across the nose','An approaching view catches the underside of the jet as the two turbines trade height.'),
 (767,'On the wing','A fixed camera rides the bank. The canyon rotates around the locked capsule.'),
 (815,'Slalom','The view rises above the tail as the jet cuts between sandstone towers. A crack sounds ahead.'),
 (847,'The span fractures','A push toward the arch reveals widening cracks. The first slabs break free over the flight path.'),
 (881,'Finding the opening','The pilot looks up through the visor, then back to the gap beneath the falling stone.'),
 (919,'Threading the gap','From the tail, the last strip of daylight narrows. Rescue 09 banks beneath the falling arch.'),
 (945,'The collapse','The camera leads the aircraft as the slide closes behind it. The sound of falling rock follows it out.'),
 (982,'Back into sunlight','The engines brighten as the jet pitches up and clears the last rock face.'),
 (1036,'All clear','Rescue 09 passes the camera and recedes over the mesas. The beacon stays visible as the engine noise fades.')
]
BEATS=[(1,'Contact'),(109,'First attempt'),(367,'Interception'),(556,'Pullout'),(832,'Collapse'),(958,'Daylight')]
EVENTS=[(0.625,'Flyby'),(12.625,'Near miss'),(13.75,'Scrape'),(22.375,'Touchdown'),(22.56,'First lock'),(22.88,'Second lock'),(26.5,'Low pass'),(34.625,'Fracture'),(38.375,'Clearance'),(41.75,'Last pass')]
def tc(n):
 minutes,sub=divmod(n,1440)
 seconds,frame=divmod(sub,24)
 return f'{minutes:02d}:{seconds:02d}:{frame:02d}'
def cuts_data(cuts,settings):
 assert len(cuts)==len(CUES)==len(settings)==26
 out=[]
 for idx,(item,cam,expo) in enumerate(zip(CUES,cuts,settings)):
  frame,short,caption=item
  name,start,rig,mm=cam[:4];stop=cuts[idx+1][1]-1 if idx+1<len(cuts) else END
  assert start<=frame<=stop
  out.append(dict(n=idx+1,title=name,chapter=short,cue=caption,frame=frame,rig=rig,mm=mm,start=start,end=stop,angle=round(expo[0]*360,1),tc=tc(start-1),out=tc(stop),seconds=(stop+1-start)/24))
 return out
def textedit(cuts):
 intro=['FALL LINE    /    CAMERA REPORT','', '24 fps     1,080 frames     00:45:00','In and out use minutes, seconds and frames. The out point is the start of the next shot. Blender frame ranges include both ends.','']
 for i in cuts:
  intro+=['%02d   %s    →    %s     %s'%(i['n'],i['tc'],i['out'],i['title'].upper()),'     Frames %s–%s    ·    %g mm    ·    %g° shutter'%(i['start'],i['end'],i['mm'],i['angle']),'     '+i['cue'],'']
 return '\n'.join(intro)

