# Step 23 · Base assembly review

[Step 32](../docs/design/Step32.md) proposes removable rails and underside support. Preserve the unpanelized placement frame. Fit J1, J3 and J7–J9 after supported depaneling.

[Step 31](../docs/design/Step31.md) supersedes the Step 22 U14 and U23 aperture geometry. Use the updated [CAM questions](../docs/design/CAM22.md).

[Step 28](../docs/design/Step28.md) reserves TDK C3225X7R1C226M250AC for C14, C17, C20 and C23. The six remaining 22 µF parts retain the Yageo candidate. [Bias worksheet](Bias28.csv).

Step 27 selects **Same Sky PJ-102BH** at J1 for a 5.5 × 2.5 mm center-positive 12 V adapter. Fit J1 after reflow. [Selection and checks](../docs/design/Step27.md).

Step 25 updates the SET capacitor candidate and R8 evidence. See the [component register](Review25.csv) and [limits](../docs/design/Step25.md).

**Review only. No fabrication or order release.** The [Step 22 mask and stencil questions](../docs/design/CAM22.md) remain open. The board and schematic are unchanged. All counts are for one 372 × 74 mm board, before attrition or minimum order quantities.

| File | Scope |
|---|---|
| [Candidates23.csv](Candidates23.csv) | 65 proposed manufacturer part numbers covering all 217 fitted references. Edit this mapping first. |
| [BOM23-review.csv](BOM23-review.csv) | 62 surface-mount groups keyed by part number and footprint. No automatic LCSC substitutions. |
| [CPL23-review.csv](CPL23-review.csv) | 212 top-side placement records. Uses KiCad's absolute Gerber frame, in mm, with positive Y up and positive angles counterclockwise. |
| [Orientation23.csv](Orientation23.csv) | Position of pad 1 or A1 relative to the placed anchor. Check against the assembly preview for ICs, diodes, C4 and SMT connectors. |
| [THT23.csv](THT23.csv) | Fit J1, J3 and J7–J9 separately after reflow. |
| [Excluded23.csv](Excluded23.csv) | 35 test pads and 15 unpopulated references. Keep all nine LEDs off the assembly order. |

## Review gates

1. Match every candidate to a supplier record and verify package, tolerance, electrical rating, packing and availability. The candidate list is not a qualified vendor list. No live inventory, price or JLC library match is implied. Do not auto-select on the value alone.
2. R5 is a 220 mΩ damper. The [ERJ-8RQFR22V](https://industrial.panasonic.com/ww/products/pt/current-sensing-chip-resistors/models/ERJ8RQFR22V) candidate needs pulse verification against the actual startup and transient waveform. Confirm availability of R8 at exactly 40.0 kΩ, 0.1%. Do not silently substitute 40.2 kΩ. Check [buck input and output capacitance](../docs/design/Buck.md) under DC bias and [LT3045 capacitor requirements](../docs/design/LDO.md), including SET leakage. Keep the two 22 µF groups separate even though their footprints match.
3. [MGM240PB32VNN3](https://www.silabs.com/documents/public/data-sheets/mgm240p-datasheet.pdf#page=4) is the RF-pin cut-tape version. MGM240PB32VNN3R is the reel option. Confirm tray handling for [ZGM230SB27HGN3](https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf#page=3). Check the latch-off suffix of U29. Trial-fit socket and SWD hardware before ordering.
4. Compare body centers and rotations against JLC's package models. Six paste bounding boxes are asymmetric about their footprint anchors. J2 is displaced by +1.14 mm in X, J4–J6 by −0.475 mm in Y and U15/U19 by +0.40 mm in X. These are diagnostic offsets, not corrections. Check J2 shell tabs, U.FL mating centers, both RF-pin module outlines and all polarized components. Do not substitute the lower-left coordinates in Placement21.csv for the CPL without transforming the Gerbers too.
5. Specify no paste on C63, C64, R82, R83, R91 and R92. The standard KiCad plot includes their apertures even when they are excluded from placement. Request confirmation against the actual production stencil. The two RF shunts stay open and R103 stays fitted. Verify rail support, fiducials and stencil thickness with the assembler.

## Reproduction

Run from the repository root with KiCad 10. The generator creates a temporary board in memory and on disk, with F.Paste removed only on the six DNP SMD footprints. It checks every retained paste flash and compares front copper and mask commands against the unmodified plots. No project file is overwritten. The raw Step 22 export is for geometry review.

~~~sh
/usr/bin/python3 tools/assembly23.py > checks/Assembly23.txt
python3 tools/dfm22.py build/assembly23 > checks/DFM23.txt
~~~

The local build directory contains review layers only. Use SABLE-A03-09-F_Paste.gbr there to review the filtered stencil. The [assembly check](../checks/Assembly23.txt) counts 838 plotted flashes, including four coincident USB-C pairs, for 834 distinct openings. [Stencil geometry](../checks/DFM23.txt) retains the revised U23 apertures.

[JLCPCB BOM format](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly) · [JLCPCB CPL format](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)
