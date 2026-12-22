# A03 · Step 30 · LT3045 feedback returns and R5

**PCB changed. Use the current board for the next review.** Earlier copper previews and the Step 25 audit package predate this change. No changes to components, drill positions, solder paste, firmware or schematic connectivity. No fabrication release.

## Local sensing

[ADI LT3045 Rev D, pp. 16–17, Fig. 3](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf) describes sensing both output terminals. The original four negative sense traces ran through same-net F.Cu ground fill, allowing a connection to the plane near RSET. DRC could not distinguish that shortcut from the intended route.

| Rail | Positive sense, pin 10 | Negative sense, pad 2 of each part |
|---|---|---|
| Thread | U3 → C14.1 | R11 → C13 → C14 |
| Z-Wave | U4 → C17.1 | R13 → C16 → C17 |
| Zigbee | U5 → C20.1 | R15 → C19 → C20 |
| Digital | U6 → C23.1 | R17 → C22 → C23 |

All four layouts use the same local coordinates after rotation. OUTS retains a 0.18 mm trace separate from the two 0.44 mm power paths until COUT+. Its routed centerline measures 2.507 mm. The revised 0.45 mm return runs 5.435 mm from RSET through CSET to COUT−, including the portions inside lands. Four named F.Cu rule areas exclude fill and vias around the negative feedback legs. Existing stitching vias outside these areas remain. Each COUT− retains two ground vias. The internal planes are unchanged. This senses the local output capacitor. It cannot compensate the voltage drop to a remote radio.

[Geometry checks](../../checks/Kelvin30.txt) verify the tracks, sample the saved negative leg fill exclusion on a 40 µm grid and check 16 annulus points per via on both internal ground planes. [DRC and parity](../../checks/Parity30.txt) · [ERC](../../checks/ERC30.txt) · [Assembly](../../checks/Assembly30.txt). These tests do not predict noise, solder quality or mounted parasitics. Measure local ripple directly across COUT, then at the module during concurrent traffic. Avoid loading SET with a probe.

## R5 decision

Retain [Panasonic ERJ-8RQFR22V](https://industrial.panasonic.com/ww/products/pt/current-sensing-chip-resistors/models/ERJ8RQFR22V) for the prototype. It is a 220 mΩ, 1%, 250 mW resistor. VIN_BUCK connects through R5 to C4 positive, with 5.739 mm of 0.80 mm F.Cu between centers. The branch carries capacitor current only. R5 is a damper. Shorting it changes the filter.

| Condition | R5 peak power or upper estimate | R5 event energy |
|---|---:|---:|
| 12 V nominal controlled ramp | 2.94 mW | 30.45 µJ |
| 12 V fast controlled ramp, 120 µF | 7.69 mW | 59.01 µJ |
| Step 28 isolated 600 mA load step | 40.5 mW | ≤0.70 µJ in 400 µs |
| Step 29 stress discharge to 8 V | ≤153.2 mW | 34.42 µJ |

Nominal resistance, separate stimuli. For ramp calculations use C4 ESR 27 mΩ and include current decay after the ramp. The discharge bound follows from the constant-power model with equal starting voltages. Switching ripple, temperature derating, faults and recovery can change these numbers. Do not add independent peaks as if measured simultaneously.

**Recovery remains unqualified.** An ideal 8 to 12 V clamp directly on TP4 with C4 initially at 8 V gives a 57.7 W initial peak, 24.7 µs current time constant and 0.713 mJ in R5. This deliberately removes the adapter, U1 and L1 dynamics. It is a sensitivity example, not the predicted board waveform. Never apply this clamp on hardware. The [Panasonic series sheet, p. 6, ERJ 8RS/Q](https://industrial.panasonic.com/cdbs/www-data/pdf/RDN0000/AOA0000C313.pdf) specifies a 2.5× rated-voltage overload test for 5 s. At nominal R that is 0.586 V. It provides no basis here to extrapolate a repetitive microsecond rating by equal energy.

### First sample

Follow the [controlled gap procedure](Step29.md) and [power precautions](Step26.md). Capture both the discharge and the first recharge. Use a zeroed differential probe directly across R5, positive at pad 1. Neither pad is ground. Record bandwidth, sample interval, board temperature, repetition rate and TP4. Check for clipping, baseline error and inductive spikes. Repeat with faster acquisition to check convergence. Preserve the original trace.

Export a calibrated window with CSV headers `time_s,v_r5_V`. Run `python3 tools/r5trace30.py capture.csv --ohm 0.22`. Use actual four-wire resistance if available. The tool integrates V²/R assuming linear interpolation and a purely resistive voltage drop. Offset, noise and parasitic voltage contribute to the estimate. Use complete repeated cycles for mean power. Compare to the derated rating and seek manufacturer confirmation or a pulse-rated replacement if captured peaks exceed it. Until resolved, leave repetitive recovery open in the release checklist.

### Reproduce from repository root

Run with KiCad 10 after refilling and saving zones. The damper calculation reads the existing Step 29 discharge results.

```sh
/usr/bin/python3 tools/kelvin30.py
python3 tools/damper30.py
python3 tools/r5trace30.py --test
```

[Calculated stresses](../../checks/Damper30.txt) · [Step 28 filter sweep](../../checks/Bias28.txt) · [Step 29 discharge results](../../checks/Power29.txt)
