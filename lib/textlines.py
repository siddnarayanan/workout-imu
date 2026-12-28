class TextLines:
    """Text rows that redraw one changed character at a time.

    Drawing a whole row takes long enough to delay IMU samples, so callers
    set the text they want and call draw_next() whenever there is time.
    """

    def __init__(self, tft, font, x, rows, background):
        """rows is a list of (y, color) pairs."""
        self.tft = tft
        self.font = font
        self.x = x
        self.rows = rows
        self.background = background
        self.width = (tft.width - x) // font.WIDTH
        self._want = [" " * self.width for _ in rows]
        self._shown = [[" "] * self.width for _ in rows]
        self._dirty = [False] * len(rows)

    def set(self, row, text):
        text = text[: self.width]
        text += " " * (self.width - len(text))
        if text != self._want[row]:
            self._want[row] = text
            self._dirty[row] = True

    def draw_next(self):
        """Draw at most one character. Returns False if nothing was left."""
        for row in range(len(self.rows)):
            if not self._dirty[row]:
                continue
            want = self._want[row]
            shown = self._shown[row]
            for i in range(self.width):
                if want[i] != shown[i]:
                    y, color = self.rows[row]
                    x = self.x + i * self.font.WIDTH
                    self.tft.text(self.font, want[i], x, y, color, self.background)
                    shown[i] = want[i]
                    return True
            self._dirty[row] = False
        return False

    def draw_all(self):
        while self.draw_next():
            pass
