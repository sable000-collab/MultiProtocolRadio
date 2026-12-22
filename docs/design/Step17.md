# Step 17 · UART3 header orientation trial

The board in this branch has J3 near U14 at the lower edge. The schematic and connector pinout are unchanged. Base revision 3af9042 remains the reference for Step 16.

![Equal-scale routing comparison](../UART3-17.png)

## Measurements

Centers are in mm from the lower left, viewed from the component side. CW means clockwise in this view. The connector still mates vertically.

| Layout | J3 center | Signal copper (mm) | Vias | Straight spans | DRC |
|---|---|---:|---:|---:|---|
| Step 16 | 79.27, 46.92 | 618.88 | 50 | 142 | [Base](../../checks/DRC16.txt) |
| Original orientation rerouted | 79.27, 46.92 | 551.05 | 27 | 115 | [Control](../../checks/Control17.txt) |
| CW 90°, same center | 79.27, 46.92 | 545.01 | 27 | 116 | [Center](../../checks/Center17.txt) |
| CW 90°, upper offset | 82.60, 49.40 | 579.34 | 26 | 114 | [Upper](../../checks/Upper17.txt) |
| **CW 90°, lower edge** | **53.70, 5.28** | **231.03** | **15** | **79** | [Candidate](../../checks/Parity17.txt) |

A simple rotation collides with nearby parts. The same-center trial relocated D10, R67, D13 and the pull-ups. Its 6.04 mm saving over the rerouted control comes with no via reduction. Moving the rotated header near U14 saves 320.02 mm and 12 vias relative to that control. These are routed examples, not theoretical minima.

[Per-pin measurements](../../checks/UART3-17.txt) include J3 pins 2–9, their source segments and pull-up branches. The [measurement script](../../tools/uart3_compare.py) merges overlapping collinear spans on each layer. It excludes drilled length, power, ground and LED routes. The figure projects all layers onto one plane. Dots mark approximate pad positions. Only the lower-edge PCB is retained here. The control layouts are documented by measurements and reports.

## Candidate review

- J3 pin 1 is at (58.78, 6.55), upper right. The key faces the antenna edge. Pins 1 and 10 remain ground. No supply pin.
- R71, R74, R75, R76 and R79 moved to the inboard side. The local digital feed, ground stitching and part of the Zigbee TX indicator route changed. Recheck return paths before release. See the [board audit](../../checks/After17.txt).
- D13 and D14 remain at their Step 16 positions, now away from J3. Revisit the indicator locations and schematic placement note if this version is adopted.
- KiCad reports zero DRC violations, unconnected pads and schematic parity differences. Check the actual 3473-6600 socket, strain relief, cable bend and wall clearance at the lower edge before committing to this position. No mechanical fit or electrical bench test has been performed.
