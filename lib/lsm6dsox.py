import struct
from micropython import const

_WHO_AM_I = const(0x0F)
_CTRL1_XL = const(0x10)
_CTRL2_G = const(0x11)
_CTRL3_C = const(0x12)
_OUTX_L_G = const(0x22)
_OUTX_L_A = const(0x28)

_EXPECTED_WHO_AM_I = const(0x6C)

ACCEL_SCALE = 0.244e-3  # g per LSB at +/-8g
GYRO_SCALE = 35e-3  # degrees/sec per LSB at +/-1000 dps


class LSM6DSOX:
    def __init__(self, i2c, address=0x6A):
        self.i2c = i2c
        self.address = address

        who_am_i = self._read_reg(_WHO_AM_I, 1)[0]
        if who_am_i != _EXPECTED_WHO_AM_I:
            raise OSError("LSM6DSOX not found (WHO_AM_I=0x%02x)" % who_am_i)

        # Block data update (never mix two samples) + register auto-increment
        self._write_reg(_CTRL3_C, 0x44)
        self._write_reg(_CTRL1_XL, 0x4C)  # accel: 104 Hz, +/-8g
        self._write_reg(_CTRL2_G, 0x48)  # gyro: 104 Hz, +/-1000 dps

    def _read_reg(self, reg, nbytes):
        return self.i2c.readfrom_mem(self.address, reg, nbytes)

    def _write_reg(self, reg, value):
        self.i2c.writeto_mem(self.address, reg, bytes([value]))

    def read_raw_into(self, buf):
        """Fills a 12-byte buffer with raw int16 gx, gy, gz, ax, ay, az."""
        self.i2c.readfrom_mem_into(self.address, _OUTX_L_G, buf)

    @property
    def acceleration(self):
        """Returns (x, y, z) in units of g."""
        x, y, z = struct.unpack("<hhh", self._read_reg(_OUTX_L_A, 6))
        return (
            x * ACCEL_SCALE,
            y * ACCEL_SCALE,
            z * ACCEL_SCALE,
        )

    @property
    def gyro(self):
        """Returns (x, y, z) in units of degrees/sec."""
        x, y, z = struct.unpack("<hhh", self._read_reg(_OUTX_L_G, 6))
        return (
            x * GYRO_SCALE,
            y * GYRO_SCALE,
            z * GYRO_SCALE,
        )
