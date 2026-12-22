# Step 12 · Local power and radio interfaces

> Historical layout. [Step 13](Step13.md) replaces TP36–TP51 with populated recovery headers J7–J9.

Open SABLE-A03-09.kicad_pro in KiCad 10. The stem tracks the schematic revision. The [layout preview](../SABLE-A03-RF12.png) shows separate enlarged views with L3 in blue. Placement12.csv uses a lower-left origin and is for review only.

| Network | LDO | Radio | TXU0204 | Reset / BOOT | SWD | Input / output / GND |
|---|---|---|---|---|---|---|
| Thread | U3 | U19 | U20 | U21 / U22 | TP41–45 | TP7 / 8 / 9 |
| Z-Wave | U4 | U23 | U24 | U25 / U26 | TP46–51 | TP10 / 11 / 12 |
| Zigbee | U5 | U15 | U16 | U17 / U18 | TP36–40 | TP13 / 14 / 15 |

The first five 1.5 mm pads in each 2.54 mm pitch row are VTref, GND, SWCLK, SWDIO and RESETn in ascending order. TP51 adds SWO on U23. Read the MGM240P rows left to right and the ZGM230S row top to bottom. Use spring contacts and sense VTref only. Power through J1 once the power circuit is complete. Check probe clearance and pin 1 marking before release.

Each LT3045 has a separate OUTS pin 10 trace to the positive pad of C14, C17 or C20. Pins 11 and 12 carry load current. L1 joins the output and SET capacitor returns. Separate L5 islands supply each radio, its local logic and VTref. L2 and L4 share ground. UART and control use L1 and L3. Leave R82, R83, R91, R92, C63 and C64 unpopulated. Review mask, stencil, thermal paths, vias, decoupling and GPIO behavior on hardware.

All 17 original component positions and 15 original segments remain unchanged, including the six RF segments. One ground via near U23 moved from (187.50, 58.25) to (188.08, 57.375) mm to route RESET. Copper pours changed. RF performance, antenna placement, cable routing and channel selection require reference hardware tests.

## Verification and handoff

The layout contains 104 of 264 references including DNP positions and test pads, plus eight mechanical holes. Test pads require no purchase. All 160 missing footprint entries correspond to later stages. The four open connections are two each on P4V0 and 3V3_DIG. This excludes links to parts still absent from the board, including CP2108 and the supervisor. See the [project instructions](../../README.md) and [reports](../../checks/).

Next place the protected 12 V input, buck, U6 and supervisor. Reserve space for USB-C and CP2108, route the shared rails and check voltage drop. USB-C must never supply board power.

## References

- https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf
- https://www.ti.com/lit/ds/symlink/txu0204.pdf
