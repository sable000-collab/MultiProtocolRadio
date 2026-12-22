# SABLE TriLink A03 · Component review

**Hold for independent review.** Hardware snapshot [20d3216](https://github.com/sable000-collab/MultiProtocolRadio/commit/20d32160f153982d3603cface7096736c043603e). No copper, symbol, value or footprint changes. The [64-row register](../../assembly/Review25.csv) links each selection to a part record, data sheet or ordering notice. A register entry is a document screen. Stock, approved suppliers, production models, measured performance and samples remain unqualified.

The existing [candidate mapping](../../assembly/Candidates23.csv) and [review BOM](../../assembly/BOM23-review.csv) keep their generator filenames. The sole MPN change is C13/C16/C19/C22. We replaced CC0805KRX7R7BB474 with [CC0805KKX7R7BB474](https://yageogroup.com/download/specsheet/CC0805KKX7R7BB474), a documented 470 nF ±10% X7R 16 V 0805. No claim that the old code is invalid. At the listed 1.1 GΩ, a linear leakage model at 3.3 V gives 3 nA and about 99 µV error through 33 kΩ. Check hot leakage and surface contamination. R8 appears verbatim on [Vishay notice p.396](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8894/PIN-DBR-00005-2026-REV-0.pdf#page=396). Confirm a quote at 40.0 kΩ ±0.1%. A 40.2 kΩ substitution moves nominal output to 4.016 V.

## Electrical screens

- [U1](https://www.ti.com/lit/ds/symlink/tps2660.pdf), table 7.5. Enumerating R1–R3 at ±1%, both input currents at ±100 nA and threshold extrema gives 9.763–10.572 V rising UV and 14.224–15.486 V rising OV at the divider. A 12 V ±10% source would have only 228 mV at the low end before cable and fuse drop. Verify minimum voltage at VIN_FUSED relative to EF_RTN. Check supported adapter foldback, F1 clearing and D1 pulse energy together. Maintain the separate RTN pad. R4 programs approximately 1 A.
- [R5](https://industrial.panasonic.com/ww/products/pt/current-sensing-chip-resistors/models/ERJ8RQFR22V) remains on hold. For a linear 12 V rise in 10.4 ms, 100 µF draws about 115 mA, giving 2.93 mW and 30.5 µJ in 220 mΩ. An ideal abrupt 12 V step would dissipate 7.2 mJ across all series losses. Neither calculation qualifies a repetitive pulse. Compare measured integral of I²R and peak voltage with vendor pulse limits including hot restart. Confirm C4 polarity, ripple and ESR.
- [U2](https://www.ti.com/lit/ds/symlink/tps62933f.pdf) requires F, grounded RT and SS on pin 7. At 25 °C, ±1% reference and ±0.1% R8/R9 give 3.954–4.046 V before regulation errors. L2 ripple at 12 V, 4 V, 3.3 µH and 1.2 MHz is 0.673 A p-p, or 0.842 A at −20% L alone. Keep total LDO input capacitance in the loop assessment.
- [U3–U6](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf) SET spans 3.231–3.369 V using 98–102 µA and ±0.1% resistors, excluding offset and leakage. Combining these separate screens gives 584 mV low headroom, about 234 mV beyond 350 mV dropout at 300 mA. This is a screening estimate across mixed conditions. Recheck over temperature, dynamic sag and noise. R10/12/14/16 at 374 Ω target roughly 401 mA limit each.
- [U7](https://www.ti.com/lit/ds/symlink/tps386000.pdf) uses four open drains and 13.3 kΩ / 2.00 kΩ ±0.1% dividers, nominal trip 3.060 V. Keep 25 ppm/K grades. Check reset release across the four slow SET ramps.
- R39/R40 at 5 V and ±1% yield 3.391–3.434 V before leakage. VBUS_RAW reaches only connector contacts, D5 and R39. Verify U12/U13 partial power behavior, both orientations and GPIO guard under suspend. Verify U16/20/24 channel directions against [TI table 6-1](https://www.ti.com/lit/ds/symlink/txu0204.pdf). Check actual firmware mappings, RF launches and recovery separately.
- [U29](https://www.ti.com/lit/ds/symlink/tps2553.pdf) needs the latch-off suffix. At 210 kΩ TI specifies 110/130/150 mA. Only 10 mA separates the 100 mA budget from the table minimum before external resistor variation. Check cable inrush. Do not drive J3 when local power is absent.

## Capacitor evidence needed

| Positions | Acceptance target at operating bias |
|---|---|
| C1, C3, C5/C6 | C1 ≥1 µF at 12 V. Verify filter impedance through high line. C5/C6 candidates are 50 V for a 35 V minimum. |
| C10/C11 | 25–35 µF combined at 4 V as a design target. Count four additional LDO input capacitors separately. |
| C12/15/18/21 | ≥4.7 µF each at 4 V |
| C14/17/20/23 | ≥10 µF each at 3.3 V with ESR below 20 mΩ and ESL below 2 nH per ADI |
| C45/51/57/59 | Verify local module transient requirements, including ≥10 µF effective at C57/C59. |

Obtain part-specific bias curves or measurements with tolerance, temperature and aging. A 22 µF ±10% part at its low initial limit must retain at least 50.5% of that value to deliver 10 µF. Voltage rating alone provides no such guarantee.

## Reproduce

Run the [assembly workflow](../../assembly/README.md) with KiCad 10 and installed standard library tables, then run `python3 tools/components25.py`. It re-exports the XML netlist, checks every BOM value, footprint, net endpoint, candidate assignment, SMT quantity and placement membership, manual installation and exclusion, and decodes Yageo nominal values and case sizes. The electrical calculations use snapshot constants. Update them if any input changes.

[Results](../../checks/Components25.txt) · [Assembly](../../checks/Assembly25.txt) · [ERC](../../checks/ERC25.txt) · [DRC and parity](../../checks/Parity25.txt) · [Open CAM decisions](CAM22.md). Clean CAD checks do not close these decisions.
