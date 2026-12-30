# FALL LINE

![Rescue 09 gets underneath the falling cabin](frames/0546.jpg)

**A one-minute canyon rescue.** Celeste loses a wing. Taro has to catch her ejecting cabin while the rest of her aircraft falls through the same airspace. The catch leaves him low, heavy, and headed straight for a collapsing stone bridge.

**[Watch or download the 2K film](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-2k.mp4)** · [HDR10](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-2k-hdr.mp4) · [Blender project](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-blender.zip) · [Sound workshop](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-sound.zip) · [All downloads and earlier cuts](https://github.com/Foxybotyy/fall-line/releases/tag/v1.0.0)

60 seconds · 2048 × 858 · 24 fps · 33 shots · Blender 5.2.2 LTS / Cycles · stereo 48 kHz

## Explore the production

- [From pitch to final cut](docs/production.md) follows the visual decisions, discarded ideas, subagents, and fixes.
- [All 33 shots](docs/shots.md) pairs each frame with its camera, timing, reason for the cut and measured render cost.
- [Sound design and radio dialogue](docs/sound.md) includes the listening cues, synthesis code, takes and rebuild steps.
- [Assets and credits](ASSETS.md) distinguishes original work, Epic MetaHumans, Poly Haven scans and generated material. The public edit includes both pilots on screen. The 3D scene uses opaque visors in place of the sample heads.
- [Render report](docs/render.md) covers the clock, settings, verification and the limits of the measurements.

![Celeste on the return channel](frames/1270.jpg)

## Production clock

| Milestone | Elapsed |
|---|---:|
| First saved concept to delivery, including unattended time | 38 h 22 m 59 s |
| Final 2K render, first job to last frame | 5 h 36 m 46 s |
| Same run including encoding and checks | 5 h 43 m 22 s |

## Inside the repository

The [cut list](data/cues60.csv) uses one-based Blender frames and exclusive out timecodes. [Timeline data](data/story60.json) includes flight positions, events and chapter boundaries. [Production code](production) preserves selected modeling, sound and finishing passes. The release carries the large binaries separately so a clone stays small.

![The breakout](frames/1402.jpg)

Creative direction and final selections by **Foxybotyy**, made with OpenAI Codex and specialist agents. See [credits and reuse](ASSETS.md) before republishing any material.