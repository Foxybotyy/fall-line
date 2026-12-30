# Asset register and project setup

[Home](README.md) · [Downloads](https://github.com/Foxybotyy/fall-line/releases/tag/v1.0.0)

## Opening the archive

Extract **fall-line-blender.zip** to a writable directory. Keep Fall-Line.blend, fall-line-2k.mp4, mix.wav and the five files in Fall Line - Cloud Assets together. Open the file in Blender 5.2.2 LTS. The public package was reopened and checked for missing references. It has 4,453 objects, 17 retained images, a stereo mix and two ways to explore the production.

1. For the final performances, choose **EDIT | 33 shots with rendered performances** from the scene menu. Change an editor to Video Sequencer, select Sequencer & Preview, and play from frame 1. The 33 strips use the finished SDR movie, with a separate sound strip on channel 1. Frames 87 and 1270 are good checks for the two pilots. This is a cuttable picture track with baked lighting and faces.
2. Choose **Fall Line / Cloud climb / 60 seconds** for the underlying 3D work. Use camera view and scrub the timeline. Try frames 299, 546, 919 and 1402. Lower the resolution percentage before test renders. The camera scene renders directly with the sequencer disabled. The 3D pilots have dark faceplates in the public edition. Rendering the camera scene alone will therefore differ from the master, especially in close-ups. The film also went through a separate finishing pass.
3. For sound, extract **fall-line-sound.zip** separately. Follow the [session notes](docs/sound.md). The [visual scripts](production/visual) and [finishing passes](production/finish) are production snapshots for study. Some expect intermediate caches, prior scene versions or private character inputs. The assembled Blender project is the entry point. Running the scripts in alphabetical order will not recreate the film.

## Who made what

| Element | Source and treatment | What ships |
|---|---|---|
| Rescue 07 and 09 | Custom scout and recovery aircraft, moving surfaces, turbines, panel lines, markings, heat and strike damage | 3D scene and selected construction code |
| Recovery system | Custom ejectable pod, deck, mechanical capture assemblies and animation | Editable geometry and motion |
| Crew equipment | Custom suits, gloves, seats, webbing, yellow and white shells, mask, oxygen hose, comms and controls | 3D scene plus close-up stills |
| Pilots | Epic sample and Creator inputs, adapted facial controls, authored expressions, eye direction, sweat and speech timing | Rendered performances, timing code and source notes |
| Canyon | Custom relief, arch, fractures, scree, valley, flight route and debris with scan-based surface detail | Scene with packed maps |
| Weather | Custom cloud masses, distant bank, droplets and canopy movement | Five OpenVDB grids/files, scene and selected code |
| Sky and stone | Six Poly Haven assets listed below | Packed environment and surface images |
| Audio | Synthesized effects, Sound-generated voices and effects, authored editing and mix | Stereo WAV, session archive and DSP code |
| Boards | AI-generated development images made with OpenAI ImageGen | JPEG study frames in [boards](boards), separate from [Blender frames](frames) |

## Character provenance

[MetaHumans sample on Fab](https://www.fab.com/listings/0281d63e-71f7-4e07-a344-5fa721ac4d35) · [MetaHuman license and FAQ](https://www.metahuman.com/en-US/license) · [Epic content terms](https://www.unrealengine.com/en-US/eula/content) · [Unreal Engine terms](https://www.unrealengine.com/en-US/eula/unreal)

The local sample contained Taro, Ada and common resources. Unreal Engine 5.9.0 was used for export. Taro supplied the recovery pilot. Ada was the early casting choice for the scout. Celeste supplied the selected Creator head and 8K colour, cavity and normal maps. Her performance setup adapted Ada’s rig and retained shared eye, groom and fine-detail elements.

The original pipeline used the face skeletal mesh and original UVs, face colour, normal, roughness, cavity, baked groom attributes, iris mask, sclera colour and normal, and skin micro-normal. Blender used a subset of facial controls. The radio performance was animated for this film.

The sample and the newer Creator tooling have distinct provenance. Public redistribution rights for the original sample source files were not verified. No raw Epic heads, extracted maps or full MetaHuman project are supplied. Anyone rebuilding the face pass should acquire the sample through Epic and Celeste through Creator under their own applicable terms. Match the head to the helmet socket, bind the eyes and mouth, adapt the controls to the chosen topology and check the lip timing against the WAV. The timing scripts are reference material, not a drop-in replacement rig.

## Packed Poly Haven inputs

All six are [CC0 under Poly Haven’s asset license](https://polyhaven.com/license). The fictional gorge draws on Kenya’s Hell’s Gate and Ol Njorowa as visual references. No reference photographs are projected onto the canyon.

| Asset | Contribution |
|---|---|
| [Kloofendal 38d Partly Cloudy, Pure Sky](https://polyhaven.com/a/kloofendal_38d_partly_cloudy_puresky) | Environment light and reflections |
| [Aerial Rocks 02](https://polyhaven.com/a/aerial_rocks_02) · Rob Tuytel | Colour and height, 2K |
| [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) · Rob Tuytel | Colour and height, 2K |
| [Cliff Side](https://polyhaven.com/a/cliff_side) · Dario Barresi, James Ray Cock, Jenelle van Heerden | Colour, displacement and roughness, 4K |
| [Rock Face](https://polyhaven.com/a/rock_face) · Greg Zaal, Dario Barresi | Colour and displacement, 2K |
| [Sandy Gravel 02](https://polyhaven.com/a/sandy_gravel_02) · Dario Barresi | Colour, displacement and roughness, 2K |

## Reuse

This is a public production archive. No blanket license is granted for the film, code, voices or artwork. Third-party materials retain their respective terms. Epic Games owns the Unreal Engine and MetaHuman marks. This production is independent of Epic Games and Poly Haven.