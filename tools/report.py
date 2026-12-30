"""Rebuild the illustrated cut list and verify the production timing ledger."""
import csv
from pathlib import Path
from decimal import Decimal
from collections import defaultdict

root = Path(__file__).resolve().parents[1]
def rows(name):
    with (root/'data'/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

cost = {}
batch = defaultdict(list)
for row in rows('frames.csv'):
    n = int(row['frame'])
    assert n not in cost
    cost[n] = Decimal(row['seconds'])
    batch[row['batch']].append(cost[n])
assert sorted(cost) == list(range(1,1441))
assert sum(cost.values()) == Decimal('20159.605')
for name, times in batch.items():
    print(name, len(times), sum(times))
print('Slowest frame', max(cost,key=cost.get),max(cost.values()))
why = """Establish both silhouettes in the same moving view before the first failure.
Put a person behind the alarm so the damage has a consequence.
Let the detached wing show the direction of the fall.
Connect Taro’s eyeline to the previous exterior.
Compress a decision into a half-second thumb movement.
Transfer the viewer’s attention from the wreck to the smaller target.
Let the viewer acquire the target through the same glass as Taro.
Use a fixed wing edge to measure the speed of the falling hull.
Reset the geography before changing screen direction again.
Bring the rocks into the foreground so the evasive movement reads.
Keep the failed approach continuous so the obstruction is visible.
Give the near miss a lasting physical mark on the engine.
Hold long enough for a flinch and a deliberate refocus.
Push away from the exhaust to show renewed acceleration.
Reveal the new vertical relationship before the capture.
Spend four seconds on the mechanics. The audience needs to see why the pod stays put.
Show extra mass through engine tilt before the horizon returns.
Confirm survival before turning attention back to the terrain.
Reverse the perspective so the recovery aircraft becomes the floor.
Use the shrinking gap between aircraft and shadow to measure altitude.
Orbit long enough to prove the capsule is secure.
Let the ground rotate around a stationary reference.
Use one brief exterior to redirect the eye between spires.
Introduce the next obstacle from the pilot’s restricted view.
Show where the first fracture begins before debris fills the frame.
Return to Taro for the decision about the remaining gap.
Look forward from the tail so the last light becomes a target.
Reverse the camera to confirm the aircraft cleared the falling stone.
Let speed decay gradually and give the rescue room to register.
Erase the familiar horizon to start a quieter kind of uncertainty.
Use the instruments as a visual anchor while Taro asks for a response.
Stay with Celeste through the inhale, the question and the start of the reaction.
Give the release of tension to the widening landscape.""".splitlines()
shots = rows('cues60.csv')
assert len(shots)==len(why)==33
lines=['# The 33-shot edit','[Home](../README.md) · [Cut data](../data/cues60.csv) · [Sound](sound.md)','Timecode is minutes, seconds, frames at 24 fps. Out points are exclusive. Render costs sum measured frame times. The editorial notes explain what each cut contributes.']
next_frame=1
for s,note in zip(shots,why):
    a,b,f=[int(s[k]) for k in ('Start frame','Last frame','Reference frame')]
    assert a==next_frame and a<=f<=b and (root/f'frames/{f:04}.jpg').exists()
    next_frame=b+1
    lines.extend([f"## {int(s['Shot']):02} · {s['Title']}",f"![{s['Title']} at frame {f}](../frames/{f:04}.jpg)",f"**{s['Timecode in (24 fps)']} – {s['Exclusive out']}** · F{a}–{b} · {s['Camera']} · {s['Lens (mm)']} mm · {s['Shutter (deg)']}° shutter · {sum(cost[i] for i in range(a,b+1)):.1f} s render",s['Timing cue'],note])
assert next_frame==1441
(root/'docs/shots.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')