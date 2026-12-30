# The production clock

[Home](../README.md) · [Every frame](../data/frames.csv) · [Shot totals](shots.md)

The final run produced 1,440 distinct frames. The log order deliberately differs from film order. The pilot shots went through first, then the cloud ending, then the remaining canyon shots. The queue could deliver the ending for inspection while the larger flight batch continued.

| UTC milestone | Evidence | Time |
|---|---|---|
| Earliest saved concept | 03 – The Dive | 2026-12-28 19:48:33 |
| 2K production start | twoCastA log creation | 2026-12-30 04:28:10 |
| Cloud batch start | twoCloudRun0 | 05:20:02 |
| Last cloud frame | twoCloudRun0 | 06:27:37 |
| Remaining flight batch start | twoFlightRun0 | 06:28:01 |
| Final frame write | twoFlightRun0 | 10:04:56 |
| Both masters delivered | cinemaJob completion | 10:11:32 |

All Dec 30 times are UTC, rounded to seconds. The production log used UTC+1. The elapsed project window is **38:22:59**. It includes planning after the first saved board, previews, approvals, waiting, rendering and finishing. Earlier discussion has no measured start. Human work hours and concurrent agent hours cannot be inferred or added together from these files. Repository preparation is outside this window.

## Where the time went

| Batch | Frames | Sum of timed frames | Seconds/frame |
|---|---:|---:|---:|
| Pilots | 125 | 3,105.374 s | 24.84 |
| Cloud climb | 360 | 4,047.429 s | 11.24 |
| Remaining flight | 955 | 13,006.802 s | 13.62 |
| Total | 1,440 | 20,159.605 s | 14.00 |

**5:35:59.605** is the sum of per-frame timers. **5:36:46** is the wall clock including job transitions. **5:43:22** includes the last 6 minutes 36 seconds of finishing and verification. The slowest frame was F94 at 50.645 seconds. Run `python tools/report.py` from the repo to verify the ledger and regenerate the shot guide.

The initial 6–9 hour estimate was a planning range. Test frames, earlier edits and the stopped 4K run are excluded from the final 2K count. Keeping the workstation awake during the long queue used a temporary Windows SystemRequired request, released after delivery.

## From camera to file

Blender 5.2.2 LTS, Cycles, RTX 5060 Ti. The camera edit uses animated shutter and sampling controls, denoising, atmospheric depth and glare. One-based frames 1–1440 map to seconds (frame − 1) / 24. The scope image is 2048 × 858.

- **SDR** uses an AgX-rendered sequence and a [41-point print LUT](../data/rescue60.cube). The [print pass](../production/finish/printTwo.py) includes the curve, chapter metadata and encoding logic. The download uses H.264.
- **HDR10** follows a separate [scene-linear finishing pass](../production/finish/gradeTwo.py) through Rec.2020 primaries, PQ transfer and dithered 10-bit HEVC. Check the SDR edition on ordinary displays. The HDR checks covered the data and metadata. A calibrated display review is not documented.
- **Checks** covered 1,440 presentation timestamps, keyframes at the cuts, duplicate and flat-frame detection, and a comparison against camera originals. The SDR decode reported no repeated frames. Both prints returned zero measured offset at 26 audio cues. Decoded channel correlations against the WAV were 0.99987 and 0.99986. The AAC tracks are lossy.

The frame ledger is a cleaned extract of the three render logs. Raw machine paths and unrelated diagnostics are omitted.