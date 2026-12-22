# A03 · Step 16 · Return paths and assembly review

The board and schematic remain an engineering draft. The copper changes preserve the electrical netlist, connector locations and external-only supply. The only component land change is C4. Use [Placement16.csv](../../project/Placement16.csv) with the current board.

## Copper changes

- Rerouted the long Zigbee TX and RTS runs on L3. Their former 187.4 mm parallel section had 0.25 mm edge clearance. The two long sections over that interval now have 1.05 mm clearance. The closer transition near the bridge is outside this interval.
- Increased separation between Z-Wave TX and Zigbee CTS, between Z-Wave RX and the Zigbee sense lead, and between Z-Wave CTS and Zigbee reset. Moved the Zigbee TX indicator route out from under U2 and L2. It now changes layers at x = 301, y = 6 mm, then reaches D6 on the rear.
- Added 119 ground vias, mainly to tie L2 and L4 together near signal transitions. Filled unused L5 space with lower-priority ground copper in the rectangle x = 1–321, y = 2–48 mm. Existing supply polygons have priority. The eFuse return and antenna launch geometries remain separate.

| Geometric check | [Step 15](../../checks/Before16.txt) | [Step 16](../../checks/After16.txt) |
|---|---:|---:|
| Ground vias | 204 | 323 |
| Radio UART vias farther than 3 mm from a ground via or grounded through-hole pad | 32 of 43 | 3 of 43 |
| Largest such distance | 12.77 mm | 4.87 mm |
| L6 radio UART centerline over a void in L5 | 17.87 mm | 6.67 mm |
| Largest gap-free horizontal L3 overlap with 0.25 mm edge spacing involving a radio UART, screened at ≥30 mm | 187.4 mm | None found |

The [screening script](../../tools/audit16.py) counts the twelve TX, RX, RTS and CTS nets between series parts, bridge and translators. Lengths include branches. A 3 mm distance is a review threshold. The script samples adjacent filled zones at ≤0.1 mm intervals using segment midpoints. Via clearances count as voids. It tests horizontal spans separately and does not model coupling, impedance or actual return current.

Three transitions merit scope checks, particularly ZW_CTS_N at (73.8, 31.9). The others are ZB_CTS_N at (51.7, 34.3) and ZB_RX at (50.0, 34.4). L6 still has 54.75 mm of combined UART length over supply copper. Check edge quality and return continuity at these boundaries. Run simultaneous traffic at the intended firmware rates and monitor CTS stalls and packet errors. Repeat during transmit bursts and with all LED options fitted.

## Mechanical and assembly checks

| Item | Finding and disposition |
|---|---|
| C4 | Panasonic EEHZC1V101P standard F. Replaced generic 4.4 × 2.5 mm pads at a 3.0 mm gap with 4 × 2 mm at a 3.1 mm gap. Positive connects to R5. The 8 × 10.5 mm STEP envelope is approximate. Nominal part dimensions are 8 × 10.2 mm. |
| U3–U6 | The MSE land dimensions match nominal exposed metal, 1.651 × 2.845 mm. EP13 is grounded. Check stencil coverage and voiding on the first assembly. |
| U14 | The plotted front mask uses rounded openings expanded by 60 µm. This leaves 80 µm webs in each row and about 57 µm between the nearest corner lands. Obtain written CAM confirmation of web retention or an approved alternate mask strategy before ordering. Do not reduce the specified expansion to force a wider web. |
| J2, J3, J4–J6 | Check plug overhang, key orientation, U.FL seating and cable strain relief on actual parts. Verify the isolated USB test sequence from Step 15 before connecting a Pi. |

The fabricator lists a 0.10 mm soldermask bridge capability with notes about copper spacing and color. Copper spacing and residual mask width are different dimensions. Confirm the actual mask data with the chosen fabrication service. No manufacturing package has been issued.

## Electrical cross-checks

Checked the DGS mapping of U13 (common 4/6, selected path 3/7, S on 1, OE on 9), the three-pin D3–D5 ground on 3, and the PW TXU0204 directions (2/3 to 13/12, 11/10 to 4/5). U2 RT pin 1 is grounded for nominal 1.2 MHz. These are pin and topology checks. Validate USB back-power behavior, local ripple, thermal rise and recovery on hardware.

## Sources

- [Panasonic hybrid capacitor land patterns, standard products, size F](https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/DMD0000COL4.pdf) and [EEHZC1V101P](https://na.industrial.panasonic.com/products/capacitors/polymer-capacitors/lineup/polymer-hybrid-aluminum-electrolytic-capacitor/series/80/model/121630)
- [Analog Devices LT3045, MSE pinout and package](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf)
- [Silicon Labs CP2108, page 18](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf) and [JLCPCB capabilities](https://jlcpcb.com/capabilities/Capab)
- TI [TS3USB30E](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf), [TPD2E2U06](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf), [TXU0204](https://www.ti.com/lit/ds/symlink/txu0204.pdf) and [TPS62933](https://www.ti.com/lit/ds/symlink/tps62933.pdf)
