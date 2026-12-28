#!/usr/bin/env python3
"""Run the board's rep counter on recordings copied to this computer.

Usage: tools/count_reps.py recordings/*.csv
"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from reps import RepCounter

if len(sys.argv) < 2:
    sys.exit(__doc__.strip())

for path in sys.argv[1:]:
    counter = RepCounter()
    times = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            t_us = int(row["t_us"])
            if counter.update(t_us, float(row["ax_g"])):
                times.append("%.1f" % (t_us / 1e6))
    print("%s: %d reps" % (path, counter.count))
    if times:
        print("  finished at (s):", " ".join(times))
