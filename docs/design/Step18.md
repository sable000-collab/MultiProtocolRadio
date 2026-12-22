# Step 18 · Service port at the lower edge

Adopt the [lower-edge trial](Step17.md) with J3 centered at (53.70, 5.28) mm from the bottom left. The shroud opening faces the antennas. Pin 1 is at the upper right in the component view. Keep the ribbon stripe on this end. The keyed 2×5 interface still carries eight signals and two grounds. No schematic or BOM change.

## Indicators

D13 (TX) and D14 (RX) are now left of J3, 6 mm apart. Both remain unpopulated 3 mm through-hole positions. R77 and R78 remain fitted. The [placement file](../../project/Placement18.csv) gives pad 1 coordinates for the LEDs, not lens centers.

| CP2108 indicator net | Step 17 | Step 18 | Vias before / after |
|---|---:|---:|---:|
| AUX_TX_LED | 77.93 mm | 26.50 mm | 4 / 2 |
| AUX_RX_LED | 86.44 mm | 30.96 mm | 5 / 3 |

Lengths cover the named nets only. [Service checks](../../checks/Service18.txt) confirm the eight J3 signal nets retain 231.03 mm and 15 vias in total.

## Mechanical limits

The [3M 3473-6600](https://www.3m.co.uk/3M/en_GB/p/d/v000060292/) is the intended socket. The [3473 drawing](https://datasheet.octopart.com/3473-6600-3M-datasheet-7278282.pdf) lists a nominal length of 17.3 mm. A centered socket spans x = 45.05–62.35 mm. The 22 × 10 mm screening rectangle at x = 42.70–64.70 and y = 0.28–10.28 mm is free of other footprint bodies. This rectangle is a layout check, not the manufacturer's mating envelope.

The generic KiCad header body extends to 0.83 mm from the lower edge. Check physical key engagement, extraction access, cable exit, bend, strain relief and wall clearance with the assembled harness before fabrication release. Route the ribbon inward if the wall obstructs the outer exit.

## Verification

[ERC](../../checks/ERC18.txt) and [DRC with schematic parity](../../checks/Parity18.txt) are clean. [Board checks](../../checks/Checks18.txt) cover 898 numbered pads. The [return path review](../../checks/After18.txt) still flags three radio UART vias farther than 3 mm from a ground via or through-hole ground pad, unchanged from Step 17. Review these separately before release.
