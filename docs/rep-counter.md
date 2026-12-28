# Building the curl counter

The board counts curls live while it records a set. This continues from the [first recording](first-10-curls.md).

## How we got here

1. **Started with a guess.** In the first recording, 10 curls could be counted by checking when the X acceleration crossed fixed levels. Those levels were picked from that one set, so they needed testing on others.
2. **Recorded four test sets:** slow curls, fast curls, curls done as with dumbbells (the wrist twists when the arm is relaxed), and ordinary movement that should count as zero. They came through as one 99-second file, which was split up by looking at the movement.
3. **Picked the axis.** X points along the forearm, so twisting the wrist barely changes it, while Y and Z change a lot. The counter uses X alone.
4. **Dropped the fixed levels.** The X levels shifted between recordings. The counter instead looks for a drop of at least 0.6 g and then a rise of at least 0.6 g, within 6 seconds.
5. **Checked the settings weren't finely balanced.** The counts on these recordings stayed the same for any drop size from 0.5 to 0.8 g.
6. **Replayed the recordings** through the real `main.py` with simulated hardware, then tested it live on the board. The count on screen matched the count done by hand.

## The four test sets

![Acceleration during the four test sets, with each counted rep marked](four-test-sets.svg)

| Set | Planned | Counted |
| --- | --- | --- |
| First recording | 10 | 10 |
| Slow curls | 10 | 10 |
| Fast curls | 10 | 10 |
| Wrist-twist curls | 8 | 9 |
| Ordinary movement (about 37 s) | 0 | 0 |

The wrist-twist set was planned as 8, but the graph shows nine full, evenly spaced curls, so an extra rep is the likely explanation.

## The live test

![X acceleration during the live test, with each counted rep marked](live-test.svg)

The last curl was held near the top for about 2 to 3 seconds before the arm came down, and it was still counted.

## Counting at the top instead

A rep is counted as the arm comes back down, so the screen is one behind while the arm is held up. Counting at the top of the curl would fix that. A quick check on the same recordings still found every curl, but it also counted two arm raises during the ordinary movement. Their size, speed and height were too close to real curls to filter out safely, so the counter was left as it is.

## Limits

- It was designed using the first five sets in the table, all from one person. The live test is the only check on new data so far.
- A curl that takes more than 6 seconds, including a long hold at the top, is not counted.
- Raising and lowering the forearm for another reason can count as a rep.
- It has only been tested on curls, with the sensor's X axis pointing along the forearm toward the hand.
