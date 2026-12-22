# TriLink A03 · Impedance review for quotation

Please quote one six-layer 372 × 74 mm PCB design, 1.6 mm nominal, green mask. Confirm **JLC06161H-3313** without suffix or return the exact proposed alternative. Preserve the finished outline, RF launches, component lands and mask openings. Send proposed changes for approval before tooling.

| Class | Target | Reference | Drawn width | Pair edge gap | Nominal outside GND gap |
|---|---|---|---:|---:|---:|
| RF on F.Cu | 50 Ω single-ended ±10% | L2 GND | 0.150 mm | — | 0.200 mm |
| USB on F.Cu | 90 Ω differential ±10% | L2 GND | 0.170 mm each | 0.250 mm | 0.250 mm |

- RF includes U15.33–J4.1, U19.33–J5.1 and U23.3–R103.1 plus R103.2–J6.1. Keep the series link and unpopulated shunt lands.
- USB includes PORT_DP/DM and USB_DP/DM. Apply the pair geometry to the parallel runs. Preserve the Type-C orientation crossover, ESD fanout and U13/U14 escapes. Side ground varies across the layout. Confirm both coplanar and plane-only models. Do not apply a global resize to pads, power traces or UART.
- Provide pressed L1–L2 dielectric thickness and tolerance, material and design Dk with frequency, outer finished copper, top and bottom etched widths, mask profile and predicted impedances. Confirm whether finished copper is 35 or 40.64 µm. If your solver uses a different effective substrate height, identify it.
- Return any proposed width/gap changes with the production stack drawing. State how short traces are handled and whether separate representative coupons and a TDR report for both classes are included. Quote any added cost separately. Do not extend the RF feeds for testing. No production authorization.
