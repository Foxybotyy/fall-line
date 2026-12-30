# Making Fall Line

[Home](../README.md) · [Frame-by-frame timing ledger](../data/frames.csv) · [All 33 camera decisions](shots.md)

## A chase with a reason to get closer

The first question was what could happen in thirty seconds. A rescue pilot diving into a crumbling canyon offered a clear objective, an altitude limit and a target that could move independently. The next decision gave the target a face. The failing craft became Celeste’s white Rescue 07. Taro’s orange Rescue 09 would have to put a mechanical deck under her falling pressure cabin while the rest of 07 fell beside them.

| Free fall | Visual contact | The dive |
|---|---|---|
| ![Free fall](../boards/concept-01.jpg) | ![Visual contact](../boards/concept-02.jpg) | ![Dive](../boards/concept-03.jpg) |

| The catch | Daylight |
|---|---|
| ![Catch](../boards/concept-04.jpg) | ![Daylight](../boards/concept-05.jpg) |

These generated boards established scale, direction and the change in light. The production renders use animated 3D geometry. The [pacing reference supplied during development](https://x.com/rifqiartstudio/status/2137554218248753658) was a creative reference. No footage or audio from that post is bundled here.

## Why the length changed twice

The first minute-long layout made the viewer wait too long for the danger. The action revision added angle changes, close passes and first-person views. Some cuts then came too quickly to understand the rescue. The 45-second version concentrated the action around the first miss, second approach, capture and escape. Compare the layout, action cut and 45-second review in the [release](https://github.com/Foxybotyy/fall-line/releases/tag/v1.0.0).

The final minute preserves 1,080 frames of canyon action and adds 360 frames for the crew. Compare the half-second throttle insert at F97–108 with the four seconds given to the capture at F460–555. The thumb needs only one movement. The capture needs a visible approach, impact, suspension travel and two locks. Cutting between them would make it harder to tell when Celeste was safe.

![First approach through the wreck](../frames/0299.jpg)

## Building for the camera

**Airframes.** The wing roots, fans and exhaust were reading as simple shapes. The detail pass separated the airfoil, nacelle, moving surfaces and hub, then introduced panel seams, foil wear, fasteners, heat stains and service markings. The starboard scrape survives after the sparks die. A damaged surface gives the next angle continuity. See [airfoil](../production/visual/airfoil.py), [aircraft](../production/visual/ship2.py), [scout](../production/visual/scout4.py) and [fire](../production/visual/burn4.py).

**Pilot fit.** The seat, harness and throttle had to make sense together. The seat pan, thigh pads, lumbar insert, helmet pocket, webbing reels and console pedestals define the pilot’s reach. Loaded sleeves and padded gloves follow the hand into the controls. First-person views retain physical reference points at the canopy edge, on the flight director and on the bank indicator. The viewer can feel the aircraft rolling when the horizon disappears. See [suit](../production/visual/suit2.py) and [flight deck](../production/visual/flightdeckQ.py).

**Casting.** Unreal supplied the MetaHuman inputs. Blender was used for scene assembly, camera work, animation and Cycles rendering. Ada and Celeste were compared in the same role. The director chose Celeste in the yellow helmet. Her close-up moved from a low-resolution colour pass to 8K face maps with finer normal detail. Sweat beads, wet eye margins, blink timing and reflections give the light small features to move across.

| Ada test | Celeste test |
|---|---|
| ![Ada](../boards/159-Ada-Casting.jpg) | ![Celeste](../boards/160-Celeste-Casting.jpg) |

**The circled visor joint.** In the earlier shot the narrow strut ran across the temple and appeared to float above the cheek. The correction rebuilt the junction as a recessed gasket, a supported pivot and a continuous retaining edge. The mask gained a perforated diaphragm and a hose coupling. Celeste’s separate boom uses a sprung mount, woven guard and isolator. Inspect [Taro’s seal](../boards/Taro-Visor-Seal.jpg) and [Celeste’s microphone](../boards/Celeste-Microphone.jpg).

| Earlier F87 | Revised F87 |
|---|---|
| ![Earlier](../boards/Before-0087.jpg) | ![Revised](../boards/Flight-0087.jpg) |

**The canyon.** Early cliffs looked flat. The reference study focused on the way Kenya’s Hell’s Gate and Ol Njorowa narrow into steep passages, how eroded sections meet the wash and how loose material collects below the walls. The fictional route layers a distant plateau, broken towers, a sandy channel, scree and fracture geometry. Surface displacement carries smaller features. Shadows under the aircraft and foreground rock crossing the image supply the scale cues. See [terrain](../production/visual/terrain5.py) and [scan credits](../ASSETS.md).

![Clearance under the arch](../frames/0919.jpg)

## Trying the ending before rendering it

The extra fifteen seconds began as four stills with a sound test. The director picked the dry joke and the stronger low-pass mix. The whiteout hides the ground just as the pilots finally have a chance to speak. Taro’s check is followed by a gap long enough to wonder whether Celeste can reply.

| 45.0 s · Into cloud | 47.5 s · Lost horizon |
|---|---|
| ![Cloud](../boards/cloud-01.jpg) | ![Cockpit](../boards/cloud-02.jpg) |
| 51.0 s · Still with me? | 56.0 s · Daylight |
| ![Reply](../boards/cloud-03.jpg) | ![Breakout](../boards/cloud-04.jpg) |

The four boards became four Blender shots. Five volume files form the arrival, ridges, crest, offshore mass and distant bank. Water tracks across the canopy. The instrument view holds through Taro’s transmission. The reply is timed to Celeste’s breath and mouth movement, with Taro’s reaction crossing the cut. [Hear how the selected take was processed](sound.md).

## How the work was divided

The director chose the premise, pace, crew, cockpit fixes, mix, take and delivery size. Codex coordinated the shared frame numbers and assembled the published cut. The specialist agents worked on overlapping parts of the production. The table describes responsibilities, not exclusive file authorship.

| Subagent | Focus | Integration check |
|---|---|---|
| environment | Gorge shapes, terrain surfaces, lighting | Read the aircraft against the wall and the wash at flight speed |
| pilot | Clothing, cockpit fit, pilot equipment | Compare seat loading, hand contact and visor edges in close-up |
| edit_sound | Editorial rhythm, close passes, dialogue and mix options | Audition the new ending against stills before animating |
| cloud_shapes | Cloud banks, volume form and visibility | Keep the silhouette until the intended whiteout |
| cockpit_cloud | First-person climb, instrument cues and canopy moisture | Carry aircraft attitude through the loss of horizon |
| celeste_performance | Facial blocking, breath and lip timing | Match the approved radio take to the mouth and recovery |

The useful handoff was a frame number with a visible or audible test. F87 exposed the helmet joint. F546 showed the pod on the deck. F1278 exposed whether the lip met the teeth. Small tests like these let the team revise individual pieces before committing to the [final run](render.md).