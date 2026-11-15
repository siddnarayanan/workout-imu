import struct
from micropython import const

_WHO_AM_I = const(0x0F)
_CTRL1_XL = const(0x10)
_CTRL2_G = const(0x11)
_OUTX_L_G = const(0x22)
_OUTX_L_A = const(0x28)

_EXPECTED_WHO_AM_I = const(0x6C)

_ACCEL_SENSITIVITY_2G = 0.061e-3  # g per LSB
_GYRO_SENSITIVITY_250DPS = 8.75e-3  # degrees/sec per LSB


class LSM6DSOX:
    def __init__(self, i2c, address=0x6A):
        self.i2c = i2c
        self.address = address

        who_am_i = self._read_reg(_WHO_AM_I, 1)[0]
        if who_am_i != _EXPECTED_WHO_AM_I:
            raise OSError("LSM6DSOX not found (WHO_AM_I=0x%02x)" % who_am_i)

        self._write_reg(_CTRL1_XL, 0x60)  # accel: 104 Hz, +/-2g
        self._write_reg(_CTRL2_G, 0x60)  # gyro: 104 Hz, +/-250 dps

    def _read_reg(self, reg, nbytes):
        return self.i2c.readfrom_mem(self.address, reg, nbytes)

    def _write_reg(self, reg, value):
        self.i2c.writeto_mem(self.address, reg, bytes([value]))

    @property
    def acceleration(self):
        """Returns (x, y, z) in units of g."""
        x, y, z = struct.unpack("<hhh", self._read_reg(_OUTX_L_A, 6))
        return (
            x * _ACCEL_SENSITIVITY_2G,
            y * _ACCEL_SENSITIVITY_2G,
            z * _ACCEL_SENSITIVITY_2G,
        )

    @property
    def gyro(self):
        """Returns (x, y, z) in units of degrees/sec."""
        x, y, z = struct.unpack("<hhh", self._read_reg(_OUTX_L_G, 6))
        return (
            x * _GYRO_SENSITIVITY_250DPS,
            y * _GYRO_SENSITIVITY_250DPS,
            z * _GYRO_SENSITIVITY_250DPS,
        )
