# Sound without a score

[Home](../README.md) · [Stereo master](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-mix-b.wav) · [Session files](https://github.com/Foxybotyy/fall-line/releases/download/v1.0.0/fall-line-sound.zip)

The first sound brief was speed. The second was fear of the ground. The third was getting two exhausted people to sound as though they were speaking to each other. Each problem needed a different listening perspective.

## Building the chase

The 45-second [effects program](../production/flight_fxQ.py) creates its own signals at 48 kHz. Oscillator phase follows evolving engine speed. Band-limited noise supplies air and flame, short resonances give impacts a material, and drifting modulation keeps sustained layers moving. The script separates exterior, interior, close and field layers. Inspect `failure`, `eject`, `missed`, `rescue`, `pullout` and `arch_run` to follow the action.

The key editorial choice is when to hear the hull from the inside. A shoulder-level cut can trade a wide engine pass for close breath, a switch and the vibration carried through the seat. The two mechanical locks are staggered after touchdown so the ear can follow the mechanism even while the camera moves.

**Compare lowAB.wav with lowBB.wav** in the archive. Both cover 24.5–31.5 seconds. Mix B layers additional air pressure, rattling grit and an intake of breath over the recovery. The measured RMS difference was only 0.09 dB. The feeling of proximity comes from the changing textures and timing. The 45-second print survives separately. The extension introduces the climb bed at 42 seconds, three seconds ahead of the picture change.

## The return channel

[Sound](../ASSETS.md) supplied generated performance and effects takes, including voices, breaths, foley and grit. No music was used. Taro asks “Seven, you still with me?” Celeste catches her breath and says “You always fly this low?” The laugh carries into daylight.

The first response sounded too polished. The selected audition was **take 1**, stored as FlightLineE. The file letter is an internal identifier. The [receiver pass](../production/receiver60.py) keeps the breath and words from one continuous take at their recorded speed and pitch. It trims 0.582–3.297 seconds, rides the breath separately, compresses and saturates the signal, adds tiny delayed paths, then limits the channel to roughly 302–3490 Hz. Relay clicks and a shaped noise floor open and close with the transmission. A little crossfeed puts the voice inside the headset.

Only 51.260–54.655 seconds of the approved B master were replaced. The program checks both untouched regions sample by sample. Animation starts preparing the face before speech. Watch the lower lip on the F of “fly” at frame 1278.

## Listening map

| Seconds | Listen for |
|---|---|
| 0.375 / 0.792 | Two separate aircraft passes |
| 2.250 / 4.250 / 4.708 / 5.708 | Engine failure, throttle, ejection, cockpit |
| 12.292 / 12.625 / 13.750 | Tank explosion, near miss, scrape |
| 22.375 / 22.560 / 22.880 | Touchdown, first lock, second lock |
| 25.167 / 26.500 / 29.540 | Inside 07, ground rush, bank |
| 33.167 / 34.625 / 38.375 / 41.750 | Bridge, fracture, clearance, last pass |
| 45.000 / 47.500 | Climb, canopy spray and cloud |
| 48.958 / 51.542 / 52.875 / 55.458 / 56.000 | Radio check, breath, reply, laugh, breakout |

## Rebuild the soundtrack

Extract the session ZIP into a fresh folder. Use a working copy because these commands overwrite intermediate WAVs there. The dependencies are Python 3.12, NumPy and SciPy. Run from the extracted folder with flight_fxQ.py at its root.

```sh
python -m pip install numpy scipy
python flight_fxQ.py
python cloudRadio/sonic.py bed
python cloudRadio/pass02.py B
python receiver60.py E
```

1. The synthesis pass prints flight_fxQ.wav.
2. [sonic.py](../production/cloudRadio/sonic.py) creates an 18-second transition and climb.
3. [pass02.py](../production/cloudRadio/pass02.py) uses the [radio helpers](../production/cloudRadio/radio.py), Foley, Grit, Taro and the earlier CelesteB reading to print soundboardB.wav.
4. The receiver replaces the return call. Listen to cloudRadio/ReceiverE.wav or isolate the dialogue in ReceiverE-bus.wav.

A clean extraction and full rebuild matched the delivered stereo 24-bit WAV byte for byte on the production machine. Floating-point libraries may vary on other systems. The file has 2,880,000 samples per channel at 48 kHz, about −18.7 LUFS integrated and −3.1 dB true peak.

SHA-256 `dcadaec3ec5c18644793b10504a365cb2039f3ee356b12889f461719c2baaf5c`