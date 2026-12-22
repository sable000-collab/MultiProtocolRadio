# A03 · Step 32 · Mechanical assembly review

**Quote one 372 × 74 mm finished board per carrier position.** Preserve the Step 31 outline, copper, drills, BOM, placement and stencil coordinates. The illustration and table are review aids. Do not import them into the panel or send them as routing data.

![One-board fixture concept](../Fixture32.svg)

[Coordinate list](Fixture32.csv) · [Clearance results](../../checks/Mechanical32.txt) · [Supplier questions](CAM22.md)

## Ask for the least expensive supported process

[JLCPCB's PCBA size table](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) puts the bare outline within Standard single-board limits of 70 × 70 through 460 × 500 mm. The 372 mm length exceeds the usual 250 × 250 mm panel range. Obtain written classification of a one-up board with factory rails, or ask for a reusable carrier if their line cannot handle that format. Avoid ordering a customer-defined array. Confirm the delivered rail removal option and any surcharge before release.

The supplier should own final process edges, fiducials, tooling, support and depaneling. This proposal leaves room for an alternate production process. The coordinate origin is the finished lower-left corner, component side up, millimetres. Negative Y is intentional. Adding 12 to Y gives a temporary frame with its origin at the outer lower-left corner. Re-register all plots together, including the [stencil step](Step31.md), if the supplier changes frames.

- Two 10 mm rails and two 2 mm routed channels along the long edges give a 372 × 98 mm envelope. Keep the short edges open. Check conveyor support and J2 shell access. Rail width exceeds the [published minimum](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order) to allow a centered fiducial opening with 4 mm residual clearance to either rail edge.
- Three asymmetric, non-collinear optical targets on the disposable rails use 1 mm exposed copper and 2 mm mask openings without paste or holes. Four separate 2 mm NPTH positions are suggested for tooling per the [process-edge guide](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes). Confirm the actual fixture pattern, optical fields, registration at U14/U23 and any local fiducial requirement. Do not repurpose H1–H8.
- Sixteen solid 4 mm wide bridges span the channels, eight per edge, maximum pitch 62 mm. Each proposed cut line stays over 4 mm from other component courtyard boxes. Request supported router removal flush to the finished outline. No manual bending. Keep the lower edge around X = 26–66 free of tabs and scoring. R77/R78 pad edges sit only 0.85 mm from the finished edge and J3 is installed later. Confirm edge handling before ordering.
- All placed components are on top. S1–S7 identify candidate underside locations for electrically insulating 4 mm flat tips during printing and placement. The smallest nominal clearance from the tip edge to tested obstacles is 2.54 mm at S7. Check drill breakout, actual underside artwork, fixture tolerances and local pressure. Support during reflow and router removal requires separate process approval. No hot sag or deflection has been measured.

## Hardware fit and insertion order

| Interface | Nominal board check | Physical check |
|---|---|---|
| H1–H8 | Eight 3.4 mm NPTHs. Maximum X spacing 170 mm. A 7 mm insulating bearing leaves 0.854 mm to TP5 courtyard at H7. | Trial M3 hardware, including washer OD, hole play and tool access. Use insulating contact faces. No electrical bond assumed. |
| J1 | [PJ-102BH](https://www.sameskydevices.com/product/resource/pj-102bh.pdf) body projects 0.70 mm past the right edge in F.Fab. Three 1.60 mm drills. | Check full seating, switched contact and center-positive 5.5 × 2.5 mm plug. Fit after rail removal. |
| J2 | [USB4105](https://gct.co/files/drawings/usb4105.pdf) body flush left in F.Fab. Locator spacing 5.78 mm. | Confirm cable shoulder clearance, shell and locator fit, solder on shortened ground lands and insertion in both orientations. |
| J3 | 22 × 10 mm socket screen leaves 0.395 mm to C68 courtyard. | Fit after depaneling. Test actual keyed socket and ribbon fold. Key toward antennas, pin 1 upper right, switched 3V3_AUX. Verify [current harness](Step21.md). |
| J4–J6 | 5 mm wide straight lane toward +Y, center 8 mm from edge. Minimum residual gap 0.365 mm at J6 to C64, including this optional footprint. | Check vertical mating tool and strain relief with the ordered pigtail. Avoid side loading. |
| J7–J9 | 2.54 mm pitch, 1 mm nominal drills. Smallest courtyard gap 1.417 mm at J8. | Fit after rail removal. Check six individual jumper sockets and cable access with radio cables installed. |

The J1/J2 trial boxes extend 10 mm outward and span 12 mm across the plug. J3, cable lanes and screw sizes are design screens. They are not supplier maximum envelopes. Fit J1, J3 and J7–J9 after supported depaneling and inspection. Leave LEDs unpopulated. Support locally under connectors during mating tests.

[TE CSH-SGFB-200-UFFR](https://www.te.com/en/product-CSH-SGFB-200-UFFR.html) specifies a 200 mm assembly with 1.32 mm coax. Customer drawing C-CSH-SGFB-ccc-UFFR Rev A note 13 pairs 2.16 inches with 5.5 mm. Those values disagree, and the note labels the limit as a maximum. Do not infer a minimum bend radius from that note. Keep the initial exit straight and confirm the bend limit with TE before fixing the cable route. No enclosure geometry is assigned.

## Reproduction and limits

Run `/usr/bin/python3 tools/mechanical32.py > checks/Mechanical32.txt` with KiCad 10 from the repository root. The script reads actual board geometry and regenerates the SVG and CSV. Courtyard boxes include graphic strokes. Underside checks use bounding boxes of vias, drilled and bottom pads, and bottom tracks. Masked copper pours can remain beneath supports. The screen does not simulate assembly tolerances, connector plug bodies in 3D, thermal bow, fixture loads or cutting stress. Review the assembler's returned panel drawing against the finished dimensions and repeat the check after placement changes.
