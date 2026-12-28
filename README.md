# workout-imu

A MicroPython project for an ESP32-S3 board with a built-in TFT screen. It reads a 6-axis IMU (accelerometer + gyroscope) and shows live motion data and the current time on the screen. It's the starting point for a wearable workout tracker that will count reps and spot exercises from motion data.

## Features

- **Custom LSM6DSOX driver** (`lib/lsm6dsox.py`): a small I²C driver written from scratch. It checks the chip's `WHO_AM_I` register, sets the accelerometer to 104 Hz / ±8 g and the gyroscope to 104 Hz / ±1000 dps, and converts raw 16-bit readings into g and °/s.
- **Live readout on the ST7789 TFT** (135×240): acceleration and angular velocity update about 5 times per second.
- **Set recorder**: press BOOT to log 50 Hz motion data, press again to save it as a CSV file.
- **Live curl counter** (`lib/reps.py`): shows the rep count on screen while recording. Tuned on a small number of curl sets from one person, so treat it as a first version.
- **Wi-Fi + NTP time sync** so the screen shows the real time. It gives up after 15 seconds so the device never hangs without a network.
- **One-command deploy** (`tools/deploy.sh`) that copies the code to the board with `mpremote` and opens the REPL so you see live output.

## Hardware

| Part | Notes |
| --- | --- |
| ESP32-S3 board with a built-in 135×240 ST7789 TFT (e.g. Adafruit ESP32-S3 TFT Feather) | GPIO 21 powers both the TFT and the STEMMA QT I²C port |
| LSM6DSOX 6-DoF IMU breakout | Connected over STEMMA QT / I²C (SCL = GPIO 41, SDA = GPIO 42), address `0x6A` |

Pin assignments:

| Signal | GPIO |
| --- | --- |
| TFT / I²C power | 21 |
| TFT SCK / MOSI | 36 / 35 |
| TFT CS / DC / RST / Backlight | 7 / 39 / 40 / 45 |
| I²C SCL / SDA | 41 / 42 |

## Project structure

```
.
├── main.py              # App entry point: Wi-Fi, NTP, display loop
├── config.example.py    # Template for Wi-Fi credentials (copy to config.py)
├── lib/
│   ├── lsm6dsox.py      # LSM6DSOX IMU driver (written for this project)
│   ├── recorder.py      # Records samples in RAM, saves them as CSV
│   ├── reps.py          # Counts curls from forearm tilt
│   ├── textlines.py     # Screen text that doesn't hold up sampling
│   ├── st7789py.py      # ST7789 display driver (third-party, MIT)
│   └── fonts/           # Bitmap fonts for the display
├── docs/                # Graphs and write-ups of how this was built
└── tools/
    ├── count_reps.py    # Run the rep counter on copied recordings
    ├── deploy.sh        # Copy code to the board and open the REPL
    └── pull.sh          # Copy recordings from the board
```

## Getting started

1. **Flash MicroPython** onto the ESP32-S3 ([download page](https://micropython.org/download/)).
2. **Install mpremote:**
   ```bash
   pip install mpremote
   ```
3. **Set up your Wi-Fi credentials:**
   ```bash
   cp config.example.py config.py
   # then edit config.py with your network name and password
   ```
   `config.py` is git-ignored, so your credentials stay on your machine.
4. **Deploy and run:**
   ```bash
   tools/deploy.sh                    # uses the default serial port
   tools/deploy.sh /dev/cu.usbmodemXXXX  # or pass your board's port
   ```
   Run `mpremote connect list` to find the port.

To show local time, change `TIMEZONE_OFFSET_HOURS` in `main.py` (e.g. `-8` for PST, `-5` for EST).

## Recording a set

1. Press **BOOT** once the program is running. (Holding it while the board powers up enters the bootloader instead.)
2. Hold still for 2 to 3 seconds, do the set, then hold still again.
3. Press **BOOT** to stop, once per set so each set gets its own file. Wait for "Saved" before unplugging, since the recording is only in memory until then. Recordings stop and save by themselves after 3 minutes (less on boards without PSRAM).
4. Copy new recordings to `recordings/` on your computer (git-ignored):
   ```bash
   tools/pull.sh                      # or pass your board's port
   ```

Each row is `t_us,ax_g,ay_g,az_g,gx_dps,gy_dps,gz_dps`, where `t_us` is microseconds since the start. "Missed" on the screen counts samples skipped because the board was busy. File names use UTC.

The rep counter needs the sensor's X axis pointing along your forearm, toward your hand. To run it on copied recordings:

```bash
tools/count_reps.py recordings/*.csv
```

### First recording

![X-axis acceleration during 10 bicep curls, with each rep numbered](docs/first-10-curls.svg)

Ten bicep curls recorded at the wrist. See [how we got there](docs/first-10-curls.md).

### Counting reps

![Acceleration during four test sets, with each counted rep marked](docs/four-test-sets.svg)

Slow, fast and wrist-twist curls, then ordinary movement. Each red dot is a counted rep. See [how the counter was built](docs/rep-counter.md).

## Roadmap

- [x] Log IMU samples at a fixed rate for offline analysis
- [x] Rep counting for curls
- [ ] Rep counting for other exercises
- [ ] Exercise classification (e.g. squats vs. push-ups)
- [ ] Battery-friendly sampling and display sleep

## Credits

- `lib/st7789py.py` and the VGA bitmap fonts come from [russhughes/st7789py_mpy](https://github.com/russhughes/st7789py_mpy) (MIT License, © Russ Hughes and Ivan Belokobylskiy).

## License

[MIT](LICENSE)
