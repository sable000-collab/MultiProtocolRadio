# A03 · Step 31 · Mask bridges and stencil process

**Revised PCB and two library footprints. Hold fabrication for CAM and assembly feedback.** This supersedes the U14 and U23 geometry in Step 22. The filtered plots are for process review. No supplier approval, order or inspection is implied.

| Plotted feature | Step 30 | Step 31 |
|---|---:|---:|
| U14 straight mask bridges, 60 | 80 µm | 110 µm |
| U14 corner bridges, 4 | 56.8 µm | 122.7 µm |
| U14 perimeter copper and matching paste | 0.30 × 0.85 mm | 0.27 × 0.85 mm, R0.054 |
| U23 perimeter stencil, 44 | 0.28 × 0.25 mm, R0.025 | 0.30 × 0.25 mm, R0.081 |
| U23 perimeter area ratio at 100 µm | 0.683 | 0.722 |
| U23 minimum paste gap | 211.6 µm | 243.9 µm |

## U14 tradeoff

[Silicon Labs tables 5.1–5.2](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf#page=17) give a 0.30 mm maximum-material land width, 0.05 mm fabrication allowance and 60 µm minimum mask expansion. Keep 0.50 mm pitch, 8.90 mm opposing centers, full 0.85 mm length and 60 µm expansion. The 0.27 mm width and corner rounding are project choices. They preserve the published expansion in nominal artwork while meeting the [JLCPCB green 1 oz bridge screen](https://jlcpcb.com/capabilities/Capab). The new pad-to-pad clearance rule is 225 µm. The measured minimum is 230 µm. No solder mask expansion reduction or common opening is requested.

The width exceeds the typical 0.25 mm terminal but is 30 µm narrower than its 0.30 mm maximum. A centered maximum-width terminal can overhang by 15 µm per side. Verify assembly alignment and solder joints. Only 10 µm of nominal straight-web margin remains. Adding 5 µm of CAM expansion per side consumes it. Review actual mask registration, etch and opening tolerances. U14 retains 1:1 perimeter paste, a 4.25 mm square center land and nine 1 mm square windows on 1.5 mm pitch. At 125 µm foil the ideal paste volume per perimeter pin is 89% of the previous value. At 100 µm it would be only 71%. Prefer the stepped process for review.

## U23 and the print window

[ZGM230S pp. 44–46](https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf#page=44) recommends 100 µm foil and 80% paste area. Larger corner radii and a slightly longer opening shorten the wall perimeter at essentially constant area. Copper and mask remain unchanged. The 44 outer and four center openings give 79.984–79.995% coverage. Use the [print guide](https://jlcpcb.com/blog/complete-stencil-guide-lead-free-solder-paste-printing) area ratio of 0.66 and aspect ratio of 1.5 as screens. The nominal perimeter reaches 0.66 at about 109.4 µm. At 105 µm foil and both opening dimensions reduced by 10 µm with fixed radius the estimate is 0.6615. This sensitivity example is close to the limit. Avoid blanket reductions and verify actual wall taper, radii and transfer.

**Quote 100 µm locally and 125 µm elsewhere.** The [published stencil options](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) may differ from the PCBA line. A 120 µm outer region is a candidate if 125 µm is unavailable, with about 4% less nominal paste outside the step. Confirm both thicknesses before release. Uniform 120 or 125 µm fails the area-ratio screen on 44 U23 windows. Uniform 100 µm clears the geometry screen but needs separate volume qualification on U14, connectors and exposed pads.

![Proposed step in the filtered stencil](../Stencil31.svg)

The box is 30.90 × 25.50 mm from (176.85, 43.60) to (207.75, 69.10) mm, viewed from above, +Y up from the board lower left. For the unpanelized absolute X2 coordinates subtract 174 mm from Y and add 24 mm to X. Check registration against U23 center (208.500, −119.125) mm. Do not use the SVG as tooling. The [step guide](https://jlcpcb.com/blog/step-stencil-design-complete-technical-guide) suggests 1.5–2.0 mm of space. The proposed boundary clears every filtered aperture bounding box by at least 2 mm, inside and out. Confirm squeegee direction, panel rails, step transition width and corner treatment.

The thin region includes U23, U4, J6, R12, R13, R103, C15–C17 and C57–C60. In particular U4 receives 20% less nominal paste than U3/U5/U6 on a 125 µm base. Compare U4 exposed-pad print and voiding to the other regulators. Check J6 ground fillets and mechanical retention. Request SPI before placement and X-ray on U14, U23 and the LDO exposed pads. If the step cost is excessive, request a process-qualified flat 100 µm alternative before changing any artwork.

## Verification

[CAM questions](CAM22.md) · [Filtered aperture report](../../checks/Stencil31.txt) · [DRC and parity](../../checks/Parity31.txt) · [ERC](../../checks/ERC31.txt) · [Base assembly](../../checks/Assembly31.txt)

Run from the root with KiCad 10 after saving refilled zones.

```sh
/usr/bin/python3 tools/assembly23.py
/usr/bin/python3 tools/stencil31.py build/assembly23
python3 tools/components25.py
```

The filtered stencil has 838 flashes and 834 distinct component openings after coincident USB contacts. The checker covers the selected X2 shapes, U14/U23 different-net front tracks and vias, and aperture boxes. Three U.FL mask regions are outside the flash comparison. This is not a full CAM review of pours, panelization or manufacturing tolerances. Placement, net assignments and BOM remain unchanged.
