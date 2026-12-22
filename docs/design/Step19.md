# Step 19 · Radio UART ground returns

Three new through vias connect the L2 and L4 ground pours. Each has a 0.50 mm land and a 0.25 mm drill. The Zigbee CTS transition shifted from (51.70, 34.30) to (51.90, 34.80) mm to clear R51, R52 and the rear 4 V trunk. Only the local CTS tracks changed. Placement, BOM, radio launches, power traces and the UART3 connector remain as in Step 18.

| Signal | Signal via (mm) | New ground via (mm) | Previous distance | New distance |
|---|---|---|---:|---:|
| Zigbee RX | 50.00, 34.40 | 48.10, 34.30 | 3.44 mm | 1.90 mm |
| Zigbee CTS | 51.90, 34.80 | 51.90, 33.80 | 3.19 mm | 1.00 mm |
| Z-Wave CTS | 73.80, 31.90 | 73.20, 33.15 | 4.87 mm | 1.39 mm |

Distances are center to center. Coordinates are measured from the board's lower left, looking at the component side.

## Verification and limits

The [geometry audit](../../checks/After19.txt) counts nearby grounded through-hole pads and vias. The [separate return check](../../tools/returns19.py) excludes component pads. It samples the filled ground polygons at 16 points on each via annulus on each of L2 and L4. Run it on the saved board after refilling zones. All 319 ground vias passed this sampling check.

All [43 radio UART transitions](../../checks/Returns19.txt) on the TX, RX, RTS and CTS trunk nets have a qualifying ground via within 2.45 mm. The project uses 3 mm as a review threshold. This check cannot establish actual loop inductance, emissions or L5 reference continuity for rear traces. The [previous audit](../../checks/After18.txt) and current audit still show 25 other signal transitions beyond 3 mm after excluding the three corrected here. Review those separately, especially near RF keepouts and power boundaries.

[ERC](../../checks/ERC19.txt) · [DRC and parity](../../checks/Parity19.txt) · [Pad, placement and service checks](../../checks/Checks19.txt)
