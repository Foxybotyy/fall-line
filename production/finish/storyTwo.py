"""Camera, sound and scene descriptions for the extended cut."""
from storyQ import *
import json
import storyQ as baseQ
END=1440
MOVIE='Fall Line - 60s 2K.mp4'
PROXY='Fall Line - 60s Review.mp4'
PROJECT='Fall Line - 60s.blend'
GUIDE='Fall Line - 60s Shot Guide.html'
MIX='Fall Line - 60s Mix B.wav'
HDRMOVIE='Fall Line - 60s 2K HDR.mp4'
CUES=baseQ.CUES+[
 (1104,'Into cloud','Rescue 09 banks away from the canyon. The cloud closes over the aircraft and the pod as Taro climbs.'),
 (1184,'Lost horizon','Rain runs across the canopy. Taro checks the instruments and calls Celeste over the radio.'),
 (1328,'Still with me?','Celeste looks up from her instruments, catches her breath and replies, “You always fly this low?”'),
 (1402,'Daylight','The aircraft breaks through the last bank of cloud. The camera falls behind as the valley opens below.')]
BEATS=baseQ.BEATS[:-1]+[(958,'All clear'),(1081,'Into cloud'),(1141,'Lost horizon'),(1225,'Still with me?'),(1345,'Daylight')]
EVENTS=baseQ.EVENTS+[(45.,'Climb'),(47.5,'Inside the cloud'),(1175./24,'Radio check'),(1237./24,'Catching breath'),(1269./24,'Celeste replies'),(1331./24,'Laugh'),(56.,'Breakthrough')]
assert len(CUES)==33
def textedit(cuts):
 intro=['FALL LINE    /    CAMERA REPORT','', '24 fps     1,440 frames     01:00:00','In and out use minutes, seconds and frames. The out point is the start of the next shot. Blender frame ranges include both ends.','']
 for i in cuts:
  intro+=['%02d   %s    →    %s     %s'%(i['n'],i['tc'],i['out'],i['title'].upper()),'     Frames %s–%s    ·    %s mm    ·    %g° shutter'%(i['start'],i['end'],i['mm'],i['angle']),'     '+i['cue'],'']
 return '\n'.join(intro)