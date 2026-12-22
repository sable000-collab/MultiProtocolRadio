# Step 03 · Damped input filter and 4 V buck

C3 on sheet 1 and L1 with C5–C7 on sheet 2 form the input π filter. Place series R5–C4 across C5–C7 for damping, with C4 positive toward R5. Verify the provisional C4 footprint against the Panasonic drawing.

Use TPS62933FDRLR for U2. The schematic uses the pin-compatible TPS62933 symbol. Grounding RT selects 1.2 MHz typical. R6/R7 set a rising VIN_BUCK threshold near 7.79 V. U1 controls system input thresholds. With 47 nF on SS, the reference ramp takes approximately 0.8 V × 47 nF / 5.5 µA = 6.84 ms.

P4V0 = 0.8 V × (1 + 40/10) = 4 V. At 12 V and 1.2 MHz, estimated L2 ripple is 0.67 A peak-to-peak. Peak current at the combined 1.2 A LDO design load is about 1.54 A. Allow for frequency and inductance tolerances, overload and thermal limits.

L2 and C10/C11 follow the adjacent 3.3 V and 5 V operating points in TI table 10-2. Target 25–35 µF combined effective capacitance at 4 V. Check specific parts for DC bias, temperature and tolerance. Verify C5/C6 at 12–15 V.

Place C7 at pins 3/4 and C9 between pins 6/5. Keep SW small and omit a test post. Sense FB at the output capacitors with R8/R9 near U2. Keep FB, UART and antenna cables away from SW and the inductor. TP4 measures the input, TP5 the output and TP6 ground. Keep EF_RTN separate.

## Historical model and bench checks

The original NumPy/SciPy filter study used nine scenarios, a 10.4 ms linear source ramp, 85% efficiency, 80 mA base load, a 1 ms step to 1.2 A and 20 mA extra during startup. Source resistance included U1 and path losses. Damping resistance including estimated ESR was 0.247 Ω. Z was the maximum passive output impedance from 10 Hz to 1 MHz. Voltage extremes referred to TP4 and current peaks came from samples. The model omitted loop dynamics, switching, RF parasitics, eFuse response and downstream LDOs.

Start without radios. Monitor TP2 and TP4 together on startup and load release. Probe TP5 against TP6 with a ground spring at idle, 80 mA and pulses up to 1.2 A. Record overshoot, settling, temperature and spectrum. Check stability with all LDO input capacitors. The 5 mV peak-to-peak target at 20 MHz bandwidth applies to the local 3.3 V rails.

## References

- https://www.ti.com/lit/ds/symlink/tps62933.pdf
- https://www.ti.com/lit/an/snva538/snva538.pdf
- https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal60xx/
- https://industrial.panasonic.com/cdbs/www-data/pdf/RDD0000/DMD0000COL96.pdf
