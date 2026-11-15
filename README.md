# workout-imu

A MicroPython project for an ESP32-S3 board with a built-in TFT screen. It reads a 6-axis IMU (accelerometer + gyroscope) and shows live motion data and the current time on the screen. It's the starting point for a wearable workout tracker that will count reps and spot exercises from motion data.

## Features

- **Custom LSM6DSOX driver** (`lib/lsm6dsox.py`): a small I²C driver written from scratch. It checks the chip's `WHO_AM_I` register, sets the accelerometer to 104 Hz / ±2 g and the gyroscope to 104 Hz / ±250 dps, and converts raw 16-bit readings into g and °/s.
- **Live readout on the ST7789 TFT** (135×240): acceleration and angular velocity update about 5 times per second.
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
│   ├── st7789py.py      # ST7789 display driver (third-party, MIT)
│   └── fonts/           # Bitmap fonts for the display
└── tools/
    └── deploy.sh        # Copy code to the board and open the REPL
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

## Roadmap

- [ ] Log IMU samples at a fixed rate for offline analysis
- [ ] Rep counting from accelerometer peaks
- [ ] Exercise classification (e.g. squats vs. push-ups)
- [ ] Battery-friendly sampling and display sleep

## Credits

- `lib/st7789py.py` and the VGA bitmap fonts come from [russhughes/st7789py_mpy](https://github.com/russhughes/st7789py_mpy) (MIT License, © Russ Hughes and Ivan Belokobylskiy).

## License

[MIT](LICENSE)
