# A03 · Step 34 · Prototype order review

**Hold the order for supplier feedback and independent review.** Hardware baseline `5b5c380fca373a9179cfc232dd0cf3c0be953b09`. This step leaves the board, schematic, BOM and paste design unchanged. No new routing defect was identified in the checks below.

## Reproduction and limits

Run `bash tools/review34.sh` at the root of a clean disposable checkout on Linux. Use KiCad 10.0.8 with standard libraries and /usr/bin/python3 pcbnew bindings, plus Python 3 with NumPy and SciPy. Keep assertions enabled. Several tools regenerate tracked tables. Check the resulting diff. [Recorded run](../../checks/Review34.txt).

- The fresh schematic netlist matches the 272 rows of Connections.csv. Every numbered board pad matches one of 904 unique endpoints. The 1,020 physical pads include repeated numbers and unnumbered features. The 267 references include 212 SMT and 5 through-hole placements, 35 PCB-only items and 15 DNPs.
- The endpoint check exports 1,586 straight segments and 657 vias alongside the pads under build/review34. Units are mm from the lower left, Y up. Use the native board for planes, pad shapes and solder mask. ERC and DRC results apply only to enabled rules.
- The initial copper mark check lacked the front legend plot. The runner now exports it separately and keeps the filtered base paste. The 4,823-vertex contour matches the saved fill. The coordinate screen on mask, paste and legend is limited to plotted points.
- Successful calculation runs establish reproducibility of the models. They cannot establish actual loop margin, RF matching, temperature rise, backfeed or pulse survival.

## Independent pin checks

| Reference | Physical connection | Consequence and source |
|---|---|---|
| U1 | MODE 6, RTN 8 and pad 17 on /EF_RTN. Pin 9 on GND. | Current limiting with automatic retry. Check repeated stress during supply recovery. [TI TPS2660x Rev G, pp. 4 and 8–9](https://www.ti.com/lit/ds/symlink/tps2660.pdf) |
| U13 | DGS pins 4/6 to port, 3/7 to U14, 2/8 open, 9 low, 1 on VBUS_DET. | High selects the bridge. Low selects the unused pair while powered. Test unpowered leakage separately. [TI TS3USB30E, Table 4-1 and function table](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) |
| U16/U20/U24 | PW inputs 2/3 to outputs 13/12, inputs 11/10 to outputs 4/5. Pin 8 tied high on digital supply. | Translator enable follows digital power. USB loss alone does not disconnect UART. Check the separate request gates and SWD recovery during suspend and disconnection. [TI TXU0204, p. 4](https://www.ti.com/lit/ds/symlink/txu0204.pdf) |

## Decision sequence

1. **Before spending money** reconcile external findings against the same revision. Check jack fit, polarity and selected adapter using [Adapters27](Adapters27.csv). Freeze exact critical capacitor choices and verify the bridge and radio firmware pin assignments. Resolve any failure that would require new copper.
2. **Before CAM approval** obtain the [actual stack and proposed trace edits](ImpedanceRequest33.md). Repeat the impedance analysis for any change. Require confirmation of mask registration and [local stencil thinning](Step31.md), including paste delivery on U4 and J6. Agree on [support and separation](Step32.md) of the long board. Reject silent process substitutions.
3. **First article** inspect joints and shorts before applying current-limited power. Use [Bench26](Bench26.csv) and [test points](TestPoints26.csv). Check USB alone, both orders, suspend, recovery, R5 pulses, J3 limits, simultaneous loads, ripple and SWD release. Stop on unexpected rail rise or sustained retries. Qualify simultaneous RF operation before repeating the build.
