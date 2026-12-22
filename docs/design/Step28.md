# A03 · Step 28 · Capacitor selection under bias

**Review build only.** Keep C35. Change the candidate for C14, C17, C20 and C23 only. No electrical values, footprints, routing, external supply or USB power paths changed. The [assembly BOM](../../assembly/BOM23-review.csv) has 62 SMT groups for 212 placements. Never merge the two 22 µF lines by nominal value and package.

## LT3045 outputs

[ADI Rev D, pp. 13 and 16](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf) specifies at least 10 µF, ESR below 20 mΩ and ESL below 2 nH. A part can pass the capacitance test and still pose a stability risk.

| 1210, 22 µF, 16 V, X7R | Typical C at 3.3 V | Approximate impedance at 100 MHz | Apparent L | Use |
|---|---:|---:|---:|---|
| [Yageo CC1210KKX7R7BB226, p. 2](https://yageogroup.com/download/specsheet/CC1210KKX7R7BB226) | 20.9 µF | 1.7 Ω | 2.7 nH | C10, C11, C45, C51, C57, C59 |
| [TDK C3225X7R1C226M250AC](https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c3225x7r1c226m250ac.pdf) | 21.3 µF | 0.7 Ω | 1.1 nH | C14, C17, C20, C23 |

The screen uses |Z|/(2πf) in the inductive region. Yageo's own inductance plot also trends above 2 nH. TDK's ESR curve is in the low single-digit mΩ range near 1 MHz. These plots use different vendor fixtures or models. Neither is a guaranteed mounted limit. The change reduces risk without moving the local feedback connection. Do not count remote module bypasses as substitutes for the local output capacitor.

[TDK lists the M version in production](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C3225X7R1C226M250AC). It has ±20% tolerance, 3.2 × 2.5 mm body and 2.5 ±0.3 mm thickness. Check the assembly height and termination fit. Allowing the wider tolerance still yields 17.1 µF at the low initial end and 14.1 µF in the sensitivity case. Before fabrication inspect OUTS routing to each output pad and the SET ground return against ADI Fig. 3. On the first sample probe directly across each capacitor during startup and load steps. Look for sustained oscillations at full scope bandwidth, then measure steady ripple separately at 20 MHz.

## Bridge and modules

- [C35, p. 2](https://yageogroup.com/download/specsheet/CC0603KRX7R6BB225) loses approximately 17% at 3.3 V. Typical, low initial and sensitivity values are 1.83, 1.64 and 1.35 µF. Keep 0603 and C36. This resolves the package question in F-07 against [CP2108 Fig. 6.3](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf).
- Keep the separate 1 µF and 100 nF pairs for each VIO and VIOHD. C37/C39/C41 estimate around 0.96 µF each at bias. The figure specifies nominal components. A guaranteed effective 1 µF floor has not been established. Check local droop during enumeration, concurrent traffic and J3 load changes.
- C57/C59 each retain about 15.5 µF in the sensitivity case. Verify module pin transients during concurrent TX. C45/C51 use the same part.

## U2 and the input filter

At 4 V the local C10/C11 pair estimates 39.6 µF, **above** the 25–35 µF design target. Each LDO input adds about 8.7 µF (6.4 µF sensitivity vs 4.7 µF minimum). Including C28 gives 74.5 µF at low frequency. The four remote inputs connect through different branches. Their contribution to loop dynamics varies with frequency. The four 3.3 V output capacitors are downstream of regulators and are excluded from this sum.

[TI Rev D, §10.2.2.8 and Table 10-2](https://www.ti.com/lit/ds/symlink/tps62933f.pdf) gives adjacent 3.3 and 5 V examples at 1.2 MHz. Neither specifies an upper limit for this exact 4 V design. Keep both local parts pending a loop review. Removing one leaves only about 19.8 µF locally. A possible same-footprint comparison uses the existing C5 part at C11, approximately 29 µF locally at 4 V. This alternative is outside the base BOM. Compare startup, load release and loop margin before adopting it.

At the nominal 6.84 ms ramp, 74.5 µF × 4 V / 6.84 ms gives about 44 mA of local plus distributed charging current near the endpoint, excluding LDO loads. This estimate cannot predict converter stability or total startup demand. Review a distributed model before ordering. On hardware record TP4, TP5 and the farthest LDO input simultaneously at cold start and load release. Repeat with the intended 12 V adapter and all branches fitted. Check loop gain and phase where injection equipment is available.

At 12 V, C1 retains about 2.09 µF and C5–C7 total about 11.1 µF. At 15.5 V, a screening point near the upper OV threshold, C5–C7 total about 9.1 µF or 6.5 µF in sensitivity. Do not use 15.5 V as a normal supply. The [Step 26](Step26.md) filter grid now also spans C3 at 0.60, 1.00 and 1.30 µF. The 96 combinations per stimulus give 154 mV maximum modeled TP4 dip for a 600 mA step and 187 mA peak R5 current during the fast ramp. These separate stimuli exclude converter control and eFuse faults. R5 pulse qualification remains open.

## Reproduction and limits

Run from the root with KiCad 10, Python 3, NumPy and SciPy.

```sh
/usr/bin/python3 tools/assembly23.py
python3 tools/components25.py
OPENBLAS_NUM_THREADS=1 python3 tools/bias28.py
```

[Worksheet](../../assembly/Bias28.csv) · [Calculation output](../../checks/Bias28.txt). The script checks all 65 fitted ceramics against the current part mapping. Each populated curve link points to a manually read vendor plot (Yageo p. 2 or TDK p. 1). Delta is a signed percentage rounded for screening. Low initial scales the typical estimate by the lower initial tolerance. Sensitivity subtracts another three percentage points from the plotted retention and multiplies the low result by 0.85. This is an illustrative X7R stress case. It does not bound production variation, AC amplitude, aging or combined temperature and voltage behavior.

59 positions have estimates. Blank estimates cover C24–C27 (C0G sense filters), C8 (exact curve unavailable) and C9 (bootstrap differential voltage still to verify). C2 and SET entries describe points on a ramp, not charge integrals. Keep the Step 26 timing checks and verify C8, C9 and SET leakage on hardware. C4 is a hybrid, C63/C64 are unpopulated.
