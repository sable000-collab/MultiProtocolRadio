# A03 · Step 37 · JLCPCB quotation

**Estimate only, 2026-12-22.** No manufacturing release. KiCad 10.0.8, unchanged Step 36 hardware. The [interactive calculator](https://cart.jlcpcb.com/quote) was configured by dimensions before upload. It required Gerbers for the assembly flow. The figures below exclude assembly, parts, shipping, tax, process rails and any subsequent CAM changes.

## Five bare boards

Single PCB, 372 × 74 mm, one design, six layers, 1.6 mm class, FR4 TG155, green mask, white legend, ENIG 1 microinch, outer 1 oz and inner 0.5 oz, epoxy filled and capped, standard outline tolerance, remove order mark, confirm production file. Exact JLC06161H-3313, no suffix. The dialog reported 1.5384 mm ±10%, matching the nominal layer sum in [Step 33](Step33.md). Request 50 ±5 ohm RF and 90 ±9 ohm USB. No extra impedance report in this estimate.

| Item | USD |
|---|---:|
| Engineering | 33.00 |
| Boards | 17.80 |
| ENIG | 19.80 |
| TG155 | 3.99 |
| Impedance control | 33.08 |
| Four-wire test | 18.36 |
| Minimum via option | 18.82 |
| File confirmation | 1.05 |
| Total, 7–8 day build estimate | **145.90** |

The 0.25 mm calculator tier lists 0.35/0.40 mm lands. Actual vias have 0.25 mm drills on 0.50 or 0.55 mm lands (622), plus 35 with 0.30 mm drills. Ask CAM whether the wider lands qualify for a lower price without changing holes. A separate scratch copy with all 622 small drills increased to 0.30 mm passed refill DRC and parity. The alternative calculator setting returned $127.08 with the same material and stack, retaining the $18.36 test. At $18.82 savings, keep the original 0.125 mm minimum nominal ring over the 0.100 mm alternative. No alternative artwork is included.

## Upload sequence for a quote

Run `python3 tools/quote37.py` from a clean disposable checkout with KiCad, system pcbnew, ReportLab and Poppler. The assembly tools regenerate tracked review tables. Review the diff. Files are in build/quote37.

1. Use TriLink-A03-Gerber.zip only for the PCB upload. The six X2 copper files are numbered by layer. The ZIP also contains two masks, front legend, outline, filtered front paste, two drill files and Impedance.jpg. Bottom legend is empty and omitted. Check 372 × 74 mm and the plated USB slots. Verify drawing coordinates against both layer previews.
2. Request two top-side assemblies out of five, Standard PCBA, single boards. Use TriLink-A03-BOM.csv and TriLink-A03-CPL.csv separately. The 62 groups use exact MPNs for matching. No distributor stock or LCSC selections are verified. Compare all matches against [candidates](../../assembly/Candidates23.csv), especially the two distinct 22 µF groups. Retain negative CPL Y in the shared Gerber frame. Verify anchor positions, orientation and polarity against [orientation data](../../assembly/Orientation23.csv), particularly J2/J4–J6/U15/U19. No automatic centering.
3. Leave 15 DNPs and 35 board-only positions out. The five through-hole parts (J1, J3 and J7–J9) listed in [THT23](../../assembly/THT23.csv) are manual assembly after supported separation. Compare [stencil and handling options](Quote35.csv) with [CAM questions](CAM22.md). Do not accept automatic global paste reduction or a customer array. Review actual stack, impedance changes and [firmware readiness](Step36.md) before any release.
