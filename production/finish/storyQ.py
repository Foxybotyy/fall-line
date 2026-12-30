"""Editorial notes for the two-pilot cut."""
import story as first
from story import *
CUES=[
 (7,'Two ships','Rescue 07 leads. The camera slips past the white scout and picks up the orange recovery aircraft behind it.'),
 (38,'A warning','Inside the scout, Celeste turns toward the failing engine. A warning tone cuts through her breathing.'),
 (60,'Compressor stall','The starboard engine throws its cover. The outboard wing tears away as the scout dives.'),
 (87,'Visual contact','Taro tracks the damaged scout through his visor.'),
 (103,'Power in','A gloved thumb releases the detent and the pilot opens the throttle.'),
 (118,'Ejection','The pressure cabin launches clear of the scout. The camera follows the crew pod as the burning hull falls away.'),
 (153,'Into the chute','Taro looks up from the throttle as the flight director picks up the pod through the windscreen.'),
 (181,'Down the wall','Over the wing, the empty scout falls beneath the moving aircraft as rock peels off the wall.'),
 (200,'Vertical pursuit','From overhead, Rescue 09 closes on the tumbling cabin.'),
 first.CUES[5],
 (299,'First attempt','A burning wreck crosses the flight path. The pilot of Rescue 09 banks away just as the pod reaches the tray.'),
 (331,'Starboard strike','The engine housing grazes the cliff. A streak of bare metal remains after the sparks die out.'),
 *first.CUES[8:11],
 (546,'Capture','One moving shot follows the nose of the tray to the pod. The shock absorbers compress and the clamps engage in sequence.'),
 (566,'Under load','The tilted engines fight the extra weight as the pilot starts the pullout.'),
 (594,'Still here','Celeste exhales and opens her eyes inside the recovered pod.'),
 (619,'Through her eyes','From the recovered cabin, Celeste can see the orange aircraft beneath her as Taro pulls up.'),
 first.CUES[15],
 (714,'Around the spur','The camera sweeps from the tail around the starboard engine to the nose. The pod rides above the banked wing.'),
 first.CUES[18],
 (790,'Slalom','Rescue 09 banks between rock spires with the cabin locked in place.'),
 (821,'Bridge ahead','Inside the cockpit, a crack sounds beyond the windscreen as the span comes into view.'),
 *first.CUES[20:24],
 (992,'All clear','Follow Rescue 09 out of the dust and into sunlight. The camera overtakes the wing, lets the jet pass and rises over the mesas.')]
assert len(CUES)==29
EVENTS=[(.375,'Lead ship'),(.792,'Pursuit'),(2.25,'Engine failure'),(4.25,'Throttle'),(113/24,'Eject'),(5.70833,'Cockpit')]+first.EVENTS[1:7]+[(29.54,'Bank'),(33.1667,'Bridge')]+first.EVENTS[7:]
BEATS=[(1,'In pursuit'),(109,'Ejection'),(367,'Interception'),(556,'Pullout'),(832,'Collapse'),(958,'Daylight')]
EVENTS=sorted(EVENTS+[(295/24,'Tank explosion'),(604/24,'Inside 07')])
def cuts_data(cuts,settings):
 assert len(cuts)==len(CUES)==len(settings)==29
 out=[]
 for idx,(item,cam,expo) in enumerate(zip(CUES,cuts,settings)):
  frame,short,caption=item
  name,start,rig,mm=cam[:4];stop=cuts[idx+1][1]-1 if idx+1<len(cuts) else END
  assert start<=frame<=stop,(name,start,stop,frame)
  showing=mm
  label='%.1f°'%(expo[0]*360)
  if name=='Into the jaws':showing='20–28'
  if name=='All clear':showing='25–40'
  out.append(dict(n=idx+1,title=name,chapter=short,cue=caption,frame=frame,rig=rig,mm=showing,start=start,end=stop,angle=round(expo[0]*360,1),tc=tc(start-1),out=tc(stop),seconds=(stop+1-start)/24))
 return out
def textedit(cuts):
 intro=['FALL LINE    /    CAMERA REPORT','', '24 fps     1,080 frames     00:45:00','In and out use minutes, seconds and frames. The out point is the start of the next shot. Blender frame ranges include both ends.','']
 for i in cuts:
  intro+=['%02d   %s    →    %s     %s'%(i['n'],i['tc'],i['out'],i['title'].upper()),'     Frames %s–%s    ·    %s mm    ·    %g° shutter'%(i['start'],i['end'],i['mm'],i['angle']),'     '+i['cue'],'']
 return '\n'.join(intro)
