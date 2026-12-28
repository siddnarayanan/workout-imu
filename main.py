from machine import Pin, SPI, I2C
import st7789py as st7789
from fonts import vga2_8x16 as font
import gc
import struct
import time
import neopixel
import network
import ntptime
from lsm6dsox import LSM6DSOX, ACCEL_SCALE, GYRO_SCALE
from recorder import Recorder
from reps import RepCounter
from textlines import TextLines

SAMPLE_PERIOD_US = 20000  # 50 Hz
SCREEN_PERIOD_MS = 200
DEBOUNCE_MS = 50
MAX_RECORDING_S = 180

# Wi-Fi credentials live in config.py, which is git-ignored.
# Copy config.example.py to config.py and fill in your network details.
try:
    from config import WIFI_SSID, WIFI_PASSWORD
except ImportError:
    WIFI_SSID = ""
    WIFI_PASSWORD = ""

def connect_wifi():
    """Returns True if connected."""
    if not WIFI_SSID:
        print("No Wi-Fi details in config.py, skipping Wi-Fi and time sync")
        return False

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print("Connecting to network...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        # Wait for connection to establish, with a timeout so we don't hang forever
        timeout_s = 15
        for i in range(timeout_s):
            if wlan.isconnected():
                break
            print("  status:", wlan.status(), "(%d/%d s)" % (i + 1, timeout_s))
            time.sleep(1)

    if not wlan.isconnected():
        print("Failed to connect to Wi-Fi (status=%d)" % wlan.status())
        return False

    print("Connected to Wi-Fi!")
    print("Network configuration (IP, Subnet, Gateway, DNS):", wlan.ifconfig())
    return True

# This board gates power to both the TFT and the STEMMA QT I2C rail behind
# one pin; it must be driven high or neither the screen nor the IMU will respond.
power = Pin(21, Pin.OUT)
power.value(1)

led = Pin(34, Pin.OUT)
led.value(1)

# np = neopixel.NeoPixel(Pin(33), 1)
# np[0] = (255, 0, 0)
# np.write()

spi = SPI(1, baudrate=40000000, sck=Pin(36), mosi=Pin(35), miso=None)

tft = st7789.ST7789(
    spi,
    135,
    240,
    reset=Pin(40, Pin.OUT),
    cs=Pin(7, Pin.OUT),
    dc=Pin(39, Pin.OUT),
    backlight=Pin(45, Pin.OUT),
    rotation=1,
)

name = "Sidd"

wifi_ok = connect_wifi()

# ntptime.settime() sets the RTC to UTC. Adjust this if you want local time
# displayed instead (e.g. -5 for EST, -8 for PST).
TIMEZONE_OFFSET_HOURS = -8

if wifi_ok:
    try:
        ntptime.settime()
        print("Time synced:", time.localtime())
    except OSError as e:
        print("NTP sync failed:", e)

i2c = I2C(0, scl=Pin(41), sda=Pin(42), freq=400000)
imu = LSM6DSOX(i2c)

tft.fill(st7789.BLACK)
tft.text(font, "Hello " + name + "!", 10, 0, st7789.WHITE, st7789.BLACK)

# Rows on screen: clock, acceleration, rotation, recording status
CLOCK, ACC, GYR, STATUS = range(4)
lines = TextLines(
    tft,
    font,
    10,
    [(25, st7789.WHITE), (50, st7789.YELLOW), (70, st7789.CYAN), (100, st7789.GREEN)],
    st7789.BLACK,
)

recorder = Recorder(MAX_RECORDING_S * 1000000 // SAMPLE_PERIOD_US, ACCEL_SCALE, GYRO_SCALE)
reps = RepCounter()
button = Pin(0, Pin.IN, Pin.PULL_UP)  # BOOT button, reads 0 when pressed


def show_status(text):
    """Show a message right away. Only use this when not recording."""
    print(text)
    lines.set(STATUS, text)
    lines.draw_all()


def save_recording():
    """Returns True if the recording is safely on flash."""
    show_status("Saving %d samples..." % recorder.count)
    try:
        path = recorder.save()
    except OSError as e:
        print("Save failed:", e)
        show_status("SAVE FAILED: BOOT = retry")
        return False
    print("Saved", path)
    show_status("Saved: %d reps, missed %d" % (reps.count, recorder.missed))
    return True


raw = bytearray(12)
recording = False
unsaved = False  # a save failed and the data is still only in RAM
imu_ok = True
start_us = 0
button_was_down = False
button_changed_ms = time.ticks_ms()
next_screen_ms = time.ticks_ms()
next_sample_us = time.ticks_us()
show_status("BOOT = start recording")

while True:
    now_us = time.ticks_us()
    late_us = time.ticks_diff(now_us, next_sample_us)
    if late_us >= 0:
        skipped = late_us // SAMPLE_PERIOD_US
        next_sample_us = time.ticks_add(next_sample_us, (skipped + 1) * SAMPLE_PERIOD_US)
        try:
            if not imu_ok:
                imu = LSM6DSOX(i2c)  # it may have lost power, so set it up again
                imu_ok = True
                if not unsaved:
                    show_status("BOOT = start recording")
            imu.read_raw_into(raw)
        except OSError as e:
            if imu_ok:
                imu_ok = False
                print("IMU error:", e)
                if recording:
                    recording = False
                    unsaved = not save_recording()
                if not unsaved:
                    show_status("IMU ERROR: check cable")
        else:
            if recording:
                recorder.missed += skipped
                t_us = time.ticks_diff(now_us, start_us)
                recorder.add(t_us, raw)
                reps.update(t_us, struct.unpack_from("<h", raw, 6)[0] * ACCEL_SCALE)

    now_ms = time.ticks_ms()
    pressed = False
    down = button.value() == 0
    if down != button_was_down and time.ticks_diff(now_ms, button_changed_ms) >= DEBOUNCE_MS:
        button_was_down = down
        button_changed_ms = now_ms
        pressed = down

    if recording and (pressed or recorder.full):
        recording = False
        unsaved = not save_recording()
    elif pressed and unsaved:
        unsaved = not save_recording()
    elif pressed and imu_ok:
        recorder.start()
        reps.reset()
        gc.collect()  # so a collection is less likely mid-recording
        recording = True
        print("Recording...")
        start_us = next_sample_us = time.ticks_us()

    if time.ticks_diff(now_ms, next_screen_ms) >= 0:
        next_screen_ms = time.ticks_add(now_ms, SCREEN_PERIOD_MS)
        gx, gy, gz, ax, ay, az = struct.unpack("<6h", raw)
        if time.localtime()[0] < 2024:
            lines.set(CLOCK, "--:--:--")  # the clock was never set
        else:
            t = time.localtime(time.time() + TIMEZONE_OFFSET_HOURS * 3600)
            lines.set(CLOCK, "%02d:%02d:%02d" % (t[3], t[4], t[5]))
        lines.set(ACC, "ACC %.2f %.2f %.2f" % (ax * ACCEL_SCALE, ay * ACCEL_SCALE, az * ACCEL_SCALE))
        lines.set(GYR, "GYR %.1f %.1f %.1f" % (gx * GYRO_SCALE, gy * GYRO_SCALE, gz * GYRO_SCALE))
        if recording:
            seconds = time.ticks_diff(now_us, start_us) // 1000000
            lines.set(STATUS, "REC %ds  REPS %d" % (seconds, reps.count))

    if not lines.draw_next():
        time.sleep_ms(1)
