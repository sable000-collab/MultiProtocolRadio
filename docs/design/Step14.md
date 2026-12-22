# A03 · Step 14 · Supply and reset distribution

![Power copper and distribution](../SABLE-A03-Power14.png)

The external 12 V jack supplies the entire board. The input, buck, four existing LT3045 branches and supervisor now share a routed board. USB circuitry is still pending. Keep VBUS out of every supply rail.

## Layout decisions

- J1 faces the right edge. The local PJ-102AH footprint derives from KiCad's horizontal CUI footprint with the front silkscreen pulled back to 12.5 mm. The drill pattern and fabrication outline are unchanged. Verify plug insertion and sleeve switching with the purchased jack.
- F1 and D1 precede U1. Pin 9 returns to GND. Pins 6, 8 and EP17 share EF_RTN with dedicated front and rear copper. Six 0.30 mm drills outside the exposed land replace the stock in-pad thermal holes. Keep EF_RTN isolated from ground during probing. Confirm heat spreading and stencil coverage on first articles.
- C3, L1 and C5–C7 form the input filter. R5 and C4 damp it. Confirm C4 pad geometry and polarity before release. U2 is the forced continuous conduction F variant. Keep the SW node on the front only. C9 bridges BST and SW, C7 sits by VIN and GND, and R8 senses at C10. Four vias feed the L5 trunk.
- U7 monitors digital, Thread, Z-Wave and Zigbee in that order. The four upper divider resistors pick up the rails at TP17, TP8, TP11 and TP14. Keep these taps separate from high-current routes in future edits. U8–U11 use local 3.3 V supplies and open-drain reset outputs. U8 still awaits U14. Check ALL_OK at TP19, manual reset at TP20 and individual resets at TP22–TP25.

## DC estimate

[Calculation](../../tools/drop14.py) uses four simultaneous 300 mA loads. For each load sum the shared path lengths to the effective source at x = 277 mm, weighted by branch current. For example, the left side carries 900 mA to U4, 600 mA onward to U6 and 300 mA to U3. The nominal cross sections are 5 × 0.0152 mm on L5 and 1.85 × 0.035 mm on the rear. Copper resistivity at 20 °C is assumed to be 0.01724 Ω·mm²/m with a 0.00393/K coefficient.

| Load | L5 tap x (mm) | Rear run (mm) | Drop at 20 °C | Drop at 70 °C |
|---|---:|---:|---:|---:|
| U3 Thread | 53.3 | 32.68 | 36.89 mV | 44.14 mV |
| U6 Digital | 71.7 | 14.38 | 34.17 mV | 40.89 mV |
| U4 Z-Wave | 202.3 | 30.93 | 17.72 mV | 21.20 mV |
| U5 Zigbee | 355.7 | 25.38 | 7.38 mV | 8.83 mV |

The farthest branch receives an estimated 3.956 V from an ideal 4.000 V source at 70 °C. This estimate excludes ground return, via barrels, local routing, plane voids, other loads, converter tolerance and dynamic response. Verify the actual input margin at each regulator.

## Verification and release gates

KiCad 10 ERC and local DRC are clean. The [placement list](../../project/Placement14.csv) covers 171 schematic references plus eight separate mechanical holes on the board. All 80 parity differences are missing footprints. The board is incomplete.

1. Follow the [input checks](Input.md) and [buck tests](Buck.md). Compare TP5 with TP7, TP10, TP13 and TP16 using local returns at each load. Capture load steps and simultaneous transmit bursts. Check local 3.3 V ripple against the 5 mV peak-to-peak target at 20 MHz bandwidth.
2. Brown out each rail separately. Record assertion and release for all four channels, including startup with the host attached. Verify the long sense routes remain quiet during USB and UART traffic.
3. Once USB is populated, remove 12 V with the host attached. Check P4V0 and every 3.3 V rail for unintended power. Repeat with both USB-C plug orientations.

[TI TPS2660](https://www.ti.com/lit/ds/symlink/tps2660.pdf) · [TI TPS62933](https://www.ti.com/lit/ds/symlink/tps62933.pdf) · [TI TPS386000](https://www.ti.com/lit/ds/symlink/tps386000.pdf)
