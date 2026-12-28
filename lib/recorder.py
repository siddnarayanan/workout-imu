import os
import struct
import time

_ROW = "<I6h"  # microseconds since start, then raw gx gy gz ax ay az
_ROW_SIZE = struct.calcsize(_ROW)


class Recorder:
    """Holds one recording in RAM and writes it to a CSV file when stopped.

    Nothing touches flash while recording, because flash writes can stall the
    board long enough to miss samples.
    """

    def __init__(self, max_samples, accel_scale, gyro_scale, folder="recordings"):
        self.accel_scale = accel_scale
        self.gyro_scale = gyro_scale
        self.folder = folder
        self.count = 0
        self.missed = 0

        # Boards without PSRAM may not have room for the full length.
        while True:
            try:
                self._buf = bytearray(max_samples * _ROW_SIZE)
                break
            except MemoryError:
                max_samples //= 2
        self._view = memoryview(self._buf)
        self.max_samples = max_samples

        try:
            os.mkdir(folder)
        except OSError:
            pass  # already exists

    @property
    def full(self):
        return self.count >= self.max_samples

    def start(self):
        self.count = 0
        self.missed = 0

    def add(self, t_us, raw):
        """Store one sample. raw is the 12 bytes from LSM6DSOX.read_raw_into."""
        offset = self.count * _ROW_SIZE
        struct.pack_into("<I", self._buf, offset, t_us)
        self._view[offset + 4 : offset + _ROW_SIZE] = raw
        self.count += 1

    def save(self):
        """Write the recording to flash and return its path."""
        path = "%s/%s.csv" % (self.folder, self._new_name())
        partial = path + ".tmp"
        a = self.accel_scale
        g = self.gyro_scale
        try:
            with open(partial, "w") as f:
                f.write("t_us,ax_g,ay_g,az_g,gx_dps,gy_dps,gz_dps\n")
                for i in range(self.count):
                    t, gx, gy, gz, ax, ay, az = struct.unpack_from(
                        _ROW, self._buf, i * _ROW_SIZE
                    )
                    f.write(
                        "%d,%.4f,%.4f,%.4f,%.2f,%.2f,%.2f\n"
                        % (t, ax * a, ay * a, az * a, gx * g, gy * g, gz * g)
                    )
            os.rename(partial, path)
        except OSError:
            # Most likely out of space: don't leave half a file using it up.
            try:
                os.remove(partial)
            except OSError:
                pass
            raise
        return path

    def _new_name(self):
        # The random suffix keeps names unique even if the clock was never set.
        suffix = "%02x%02x" % tuple(os.urandom(2))
        t = time.localtime()
        if t[0] < 2024:
            return "noclock_%s" % suffix
        return "%04d%02d%02d_%02d%02d%02d_%s" % (tuple(t[:6]) + (suffix,))
