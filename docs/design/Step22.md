# Step 22 · Copper, solder mask and stencil review

**Engineering draft. Hold fabrication pending U14 mask disposition and stencil agreement.** The [review questions](CAM22.md) are ready for the fabricator. No production files have been submitted.

## Measured from KiCad 10 front Gerbers

| Part | Min copper gap | Min mask web | Min paste gap | Status |
|---|---:|---:|---:|---|
| U14 CP2108 | 176.8 µm | 56.8 µm | 176.8 µm | Mask review required |
| U15, U19 MGM240P | 400 µm | 400 µm | 400 µm | No change |
| U23 ZGM230S | 166.3 µm | 166.3 µm | 211.6 µm | Revised land and stencil geometry |

[Original Gerber measurements](../../checks/Before22.txt) · [Current Gerber measurements](../../checks/DFM22.txt) · [Checker](../../tools/dfm22.py)

**U23.** The original 141.4 µm corner clearance was below the [JLCPCB 150 µm different-net SMD pad spacing](https://jlcpcb.com/capabilities/Capab). The affected pairs are 11/12, 22/23, 33/34 and 44/1. The 44 perimeter lands now have 30 µm corner radii. Their centers, pitch and 0.35 × 0.25 mm envelopes remain as in [ZGM230S figure 8.4](https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf#page=44). Copper area per land decreases by 0.88%. The board rule now requires 160 µm instead of 130 µm. The legacy bounding-box check still reports 141 µm because it ignores corner radii. The DRC and Gerber screen use the actual outlines.

The 44 perimeter apertures changed from 0.313 × 0.2236 mm rectangles to 0.280 × 0.250 mm with 25 µm radii. The four center windows remain 0.4472 mm square. The resulting aperture-to-land area is 79.995–80.094%. This rounding and redistribution are project choices. Confirm them with assembly engineering before release.

**U14.** [Silicon Labs, section 5.2](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf#page=18) calls for at least 60 µm NSMD expansion all around. Retain it. There are 60 straight webs of 80 µm and four diagonal webs of 56.8 µm. JLCPCB lists a 100 µm bridge capability with notes on pad spacing and mask color. Confirm actual web retention. Matching the mask to the copper would violate the component guidance. The nine 1 mm square center apertures on 1.5 mm centers cover 49.83% of the exposed land.

**U15/U19.** Both [RF-pin modules](https://www.silabs.com/documents/public/data-sheets/mgm240p-datasheet.pdf#page=49) have 36 obround lands each with matching 1:1 paste and mask. Verify paste volume on the assembled first article.

## Print process

The [JLCPCB print guide](https://jlcpcb.com/blog/complete-stencil-guide-lead-free-solder-paste-printing) uses an area ratio target of 0.66. For a vertical-wall aperture the estimate is opening area divided by perimeter times foil thickness. It does not predict measured paste transfer. At 100 µm, U23 perimeter AR rises from 0.652 to 0.683. At 120 and 125 µm those 44 windows are below target. U14 perimeter AR at 125 µm is 0.887. Prefer a quote for a stepped foil with 100 µm at U23 and 125 µm at U14. Confirm step boundaries and neighboring parts. A uniform 100 µm foil would reduce nominal U14 paste volume by 20% relative to 125 µm. Qualify that alternative with paste inspection and first-article X-ray.

## Scope

The script reads axis-aligned flashes from this KiCad X2 export. It checks all front paste flashes and mask flash pairs, plus copper flashes on the four target packages. Four pairs of coincident USB-C mask flashes represent shared ground or VBUS pads. Three U.FL mask regions are outside the flash comparison. This is not a complete CAM, tolerance, solderability, placement or signal-integrity assessment. Recheck the RF launches on the selected production stack. Use the README commands on a filled board. To reproduce the baseline, export the board at 01f10b5 separately and pass its Gerber directory followed by --step21.
