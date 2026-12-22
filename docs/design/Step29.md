# A03 · Step 29 · Input dips and the 4 V control loop

**Keep C4, R5, C10 and C11. No extra tantalum, feedforward capacitor or layout change for this prototype.** The current circuit can buffer short interruptions. It has no guaranteed ride-through time. A part added at TP4 helps during source loss, while one at TP5 changes U2 compensation loading and has very little usable voltage swing. These are separate decisions.

[Reproducible model](../../tools/power29.py) · [Results](../../checks/Power29.txt) · [Bench records](Dips29.csv) · [Probe map](../Probes26.svg)

## What happens during a dip

U1 senses the *upstream* divider. Its modeled falling threshold is 8.97–9.71 V at the divider supply. A shallow sag can leave it enabled. A rapid input fall can also trigger reverse blocking before UVLO. After isolation, C4 supplies TP4 through R5, in parallel with C5–C7. The [Panasonic hybrid](https://industrial.panasonic.com/ww/products/pt/hybrid-aluminum/models/EEHZC1V101P) already provides 100 µF nominal downstream of U1.

[TI TPS2660x Rev G, §7.6](https://www.ti.com/lit/ds/symlink/tps2660.pdf) gives 1.5 µs nominal reverse turnoff at the specified 100 mV overdrive. Its separate UVLO turn-on test gives 250 + 14.5 × 100 = 1700 µs nominal for C2, measured to 100 mV output. This is a cold-start reference. Reconnection into residual charge, reverse-block release and a full UVLO restart can differ. Do not use FLT timing as FET timing. The typical 10.4 ms full ramp is separate.

[U2 Rev D, §§7 and 9](https://www.ti.com/lit/ds/symlink/tps62933f.pdf) gives a 1.10 V typical falling EN threshold. With 110 kΩ / 20 kΩ and typical 0.7 + 1.4 µA pull-ups the estimate is 6.92 V. Even using 1.17 V, worst divider ratio and ignoring pull-up assistance gives 7.74 V. We stop accounting at **8 V on TP4** to leave margin. This does not predict when reset asserts.

### Time from complete isolation to 8 V at TP4

| Starting point | Existing | +47 µF | +100 µF |
|---|---:|---:|---:|
| 12 V, 4 V × 0.60 A, 90% | 1.64 ms | 2.35 ms | 3.15 ms |
| 12 V, 4 V × 1.20 A, 90% | 0.80 ms | 1.16 ms | 1.57 ms |
| 11.2 V, 4.0925 V × 1.305 A, 80% | 0.37 ms | 0.59 ms | 0.84 ms |

The first two rows use C4 = 100 µF, R5 plus ESR = 247 mΩ and 11.1 µF local ceramic. The stress row uses 80 µF, 280 mΩ and 6 µF. Starting voltages are at the capacitors. Both nodes start equally charged. The solver draws constant input power, tracks the voltage across C4 independently and checks energy conservation including series losses. C1, C3, L1 energy, reverse discharge before isolation, U1 restart, adapter dynamics and switching dynamics are excluded. Additional capacitance is ideal **effective** capacitance at TP4, without a part or chemistry assumption.

Even just 1.7 ms at stress would require at least 369 µF total by ideal energy balance. An extra 100 µF adds about 156 mA on the fast U1 ramp and changes input filter damping. On P4V0 the same ideal 100 µF buys only about 11 µs for 140 mV at 1.305 A. Revisit storage only if actual TP1 and TP4 captures show a recoverable gap. First compare the available adapters and cable. For a persistent requirement resize C4, check its footprint, R5 pulse and U1 inrush, then repeat filter analysis. Avoid directly paralleling a low-ESR part across the damping branch without rechecking resonance.

## Distributed 4 V model

[TI SLUAAG4, equations 1–5 and 12, Table A-1](https://www.ti.com/lit/an/sluaag4/sluaag4.pdf) describes TPS62933. Applying the same compensation to the forced-CCM F variant is an engineering assumption. Equation 12 suggests about 149 µF at 4 V with small ESR for the slope criterion. It cannot certify phase margin. The Step 28 total of 74.5 µF by itself gives no reason to remove C11.

We use the amplifier poles at 1.2 Hz and 275 kHz, zero at 10.6 kHz and duty-dependent inner pole. The load pole and ESR zero are represented by the complex port impedance. For passive network impedance Z, the load-dependent gain factor becomes 352000 / (g I + V/Z). The resistive case g = 1 recovers the note's lumped formula. The g = 0 case approximates constant-current LDO inputs.

The ladder shares the Step 26 copper lengths and hot resistance. It includes C28 on an approximate 35 mm spur. Branch and trunk inductance span 0.1, 0.5 and 1 nH/mm as sensitivity assumptions, with 5 mΩ and 2 nH per ceramic. No field extraction, ground bounce, measured LDO admittance or switching delay is included. The sweep uses Step 28 sensitivity, typical and 130% of typical capacitance, 8/12/15.5 V input, 3.908/4/4.093 V output, 1/1.2/1.35 MHz, L2 ±20% and both load models at 1.305 A. The 15.5 V point is analytical only.

| Variant | Typical crossover | Typical phase margin | Lowest modeled margin |
|---|---:|---:|---:|
| Existing pair | 23.0 kHz | 60.9° | 53.2° |
| C11 changed to 9.5 µF effective | 26.0 kHz | 63.3° | 55.7° |
| Extra 47 µF on TP5, 50 mΩ | 15.8 kHz | 57.4° | 49.8° |

Each variant covers 1458 cases. All have one modeled unity crossing from 100 Hz to 500 kHz. **Model uncertainty matters.** For TI's 24 V to 5 V, 105.6 µF example the model gives 53.5° with 2.5 mΩ assumed ESR. TI measured 45.8°. That 7.7° difference is comparable to the base design's smallest margin above 45°. It is neither a universal correction nor a bound. Keep the loop check open.

### Four simultaneous load changes

For a 500 µs pulse of +250 mA per branch with two 10 µs shaping poles, the nominal model predicts −41 mV at TP5 and −73 mV at U3 input. C11 reduction improves the latter by less than 1 mV. The simulation solves the shared wiring impedance matrix, verifies its driving-point admittance against the ladder and compares 300 and 500 kHz truncation. The result includes incremental wiring loss. Avoid double-counting the full-load DC drop from Step 26. The 5 mV steady-state target applies to the **regulated 3.3 V outputs**. This calculation does not predict those waveforms.

## First sample

Use the [Step 26 precautions](Step26.md) and a programmable low-voltage supply or controlled interrupter. Keep USB data disconnected for initial power tests. Never short the input or use EF_RTN as scope ground. Capture actual TP1 voltage and trigger from it. Repeat with host attached only after USB-only isolation passes. Include existing loads in all limits.

1. Record shallow dips separately from open-source gaps. Sweep gap duration upwards from 50 µs, logging the first TP19 assertion and radio reset. A clean supervised restart is acceptable beyond measured hold-up. Reject chatter, sustained oscillation, latch-up or USB back-power.
2. Observe TP4, TP5 and TP7 during recovery and load release. Repeat with TP8 and TP19. Check headroom at U3 and the other branches, including J3 within U6's allocation. Inspect broadband ringing separately from steady-state noise.
3. Where practical measure loop gain with proper isolated injection at the feedback sense break on a dedicated sample. The current board has no dedicated injection link. Seek ≥45° phase margin and ≥10 dB gain margin as project targets. Without injection equipment retain an explicit unmeasured margin and use load tests for screening only.

Run from the repository root with NumPy and SciPy using `python3 tools/power29.py`. Numerical regressions check topology, energy, single crossover and convergence. No fabrication release.
