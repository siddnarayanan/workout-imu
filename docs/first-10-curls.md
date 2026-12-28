# First recording: 10 bicep curls

![X-axis acceleration during 10 bicep curls, with each rep numbered](first-10-curls.svg)

This was the first set recorded on the board. Each numbered dip is one rep.

## How we got here

1. **Started from the live readout.** The original program read the IMU about 5 times a second, only to show it on screen. That is too slow to capture the shape of a rep.
2. **Chose the test.** Bicep curls, with the sensor worn on the wrist, because curls move and rotate the forearm a lot. The plan was to hold still, do 10 curls, then hold still again.
3. **Changed the sensor settings.** The ranges went from ±2 g and ±250 °/s to ±8 g and ±1000 °/s to avoid clipping. This also fixed a bug: the driver was set to 416 Hz, not the 104 Hz its comments claimed.
4. **Built the recorder.** It samples at 50 Hz and keeps the set in RAM until it is stopped, because flash writes can stall the board. The screen redraws one character at a time between samples for the same reason.
5. **Tested it without the board.** The real `main.py` ran against simulated hardware, including an unplugged sensor, a failed save and a full 3-minute recording.
6. **Got it running on the board.** `deploy.sh` copied the files but never started the program, so it now does. The program then failed with `can't import name ACCEL_SCALE`, because an old `lsm6dsox.py` in the board's top-level folder was loaded instead of the one in `/lib`. Renaming the old copy fixed it.
7. **Recorded the set** using the BOOT button, and copied it over with `tools/pull.sh`.
8. **Counted the reps.** The X acceleration was smoothed with a 15-sample (about 0.3 s) moving average. A rep starts when it falls below -0.45 g and ends when it rises above -0.1 g.

## Results

| Check | Result |
| --- | --- |
| Reps | 10 in the X acceleration, and 10 in the Y rotation using the same method |
| Pace | 1.5 to 1.8 s between reps |
| Largest acceleration on one axis | 1.19 g (limit 8 g) |
| Largest rotation on one axis | 398 °/s (limit 1000 °/s, and over the old 250 °/s limit) |
| Timing | 26 s at about 50 Hz, with 12 of about 1,300 samples missed and a longest gap of 44 ms |

## What this doesn't show

- The thresholds were picked after looking at this set, so this isn't a tested rep counter. It needs sets at other speeds and rep counts, and everyday movement that should count as zero.
- The missed samples come about 2 seconds apart. Memory cleanup (garbage collection) is a likely cause, but that isn't confirmed.
