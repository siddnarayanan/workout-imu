from machine import Pin, SPI, I2C
import st7789py as st7789
from fonts import vga2_8x16 as font
import time
import neopixel
import network
import ntptime
from lsm6dsox import LSM6DSOX

# Wi-Fi credentials live in config.py, which is git-ignored.
# Copy config.example.py to config.py and fill in your network details.
try:
    from config import WIFI_SSID, WIFI_PASSWORD
except ImportError:
    WIFI_SSID = ""
    WIFI_PASSWORD = ""

def connect_wifi():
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
        return

    print("Connected to Wi-Fi!")
    print("Network configuration (IP, Subnet, Gateway, DNS):", wlan.ifconfig())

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

connect_wifi()

# ntptime.settime() sets the RTC to UTC. Adjust this if you want local time
# displayed instead (e.g. -5 for EST, -8 for PST).
TIMEZONE_OFFSET_HOURS = -8

try:
    ntptime.settime()
    print("Time synced:", time.localtime())
except OSError as e:
    print("NTP sync failed:", e)

i2c = I2C(0, scl=Pin(41), sda=Pin(42), freq=400000)
imu = LSM6DSOX(i2c)

tft.fill(st7789.BLACK)
tft.text(font, "Hello " + name + "!", 10, 0, st7789.WHITE, st7789.BLACK)

while True:
    t = time.localtime(time.time() + TIMEZONE_OFFSET_HOURS * 3600)
    time_str = "%02d:%02d:%02d" % (t[3], t[4], t[5])

    ax, ay, az = imu.acceleration
    gx, gy, gz = imu.gyro
    accel_str = "ACC %.2f %.2f %.2f" % (ax, ay, az)
    gyro_str = "GYR %.1f %.1f %.1f" % (gx, gy, gz)

    tft.fill_rect(0, 25, 240, 16, st7789.BLACK)
    tft.text(font, time_str, 10, 25, st7789.WHITE, st7789.BLACK)

    tft.fill_rect(0, 50, 240, 16, st7789.BLACK)
    tft.text(font, accel_str, 10, 50, st7789.YELLOW, st7789.BLACK)

    tft.fill_rect(0, 70, 240, 16, st7789.BLACK)
    tft.text(font, gyro_str, 10, 70, st7789.CYAN, st7789.BLACK)

    time.sleep(0.2)

