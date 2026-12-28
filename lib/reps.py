class RepCounter:
    """Counts curls from acceleration along the forearm (the IMU's X axis).

    At curl speeds that axis mostly shows how far the forearm is tilted, and
    twisting the wrist barely changes it. A rep is a drop of at least `swing`
    from the last high point and then a rise of at least `swing`, so it does
    not depend on the exact levels, which shift with how the strap sits.
    """

    def __init__(self, swing=0.6, max_rep_us=6000000, smoothing=0.15):
        self.swing = swing  # g
        self.max_rep_us = max_rep_us  # slower movements are not counted
        self.smoothing = smoothing  # 0 to 1 per 50 Hz sample, lower is smoother
        self.reset()

    def reset(self):
        self.count = 0
        self._value = None
        self._curling = False
        self._peak = 0  # highest value while lowered, lowest while curling
        self._left_top_us = 0

    def update(self, t_us, accel_x):
        """Add one sample, in g. Returns True if it completed a rep."""
        if self._value is None:
            self._value = self._peak = accel_x
        self._value += (accel_x - self._value) * self.smoothing
        v = self._value

        if not self._curling:
            self._peak = max(self._peak, v)
            if v > self._peak - self.swing / 2:
                self._left_top_us = t_us  # still resting near the top
            elif v <= self._peak - self.swing:
                self._curling = True
                self._peak = v
            return False

        self._peak = min(self._peak, v)
        if v < self._peak + self.swing:
            return False
        self._curling = False
        self._peak = v
        if t_us - self._left_top_us > self.max_rep_us:
            return False
        self.count += 1
        return True
