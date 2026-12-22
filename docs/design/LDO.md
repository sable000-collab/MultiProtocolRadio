# Step 04 · Four independent 3.3 V rails

| LDO | Output | Input | Output TP | Ground |
|---|---|---|---|---|
| U3 | 3V3_THR | TP7 | TP8 | TP9 |
| U4 | 3V3_ZW | TP10 | TP11 | TP12 |
| U5 | 3V3_ZB | TP13 | TP14 | TP15 |
| U6 | 3V3_DIG | TP16 | TP17 | TP18 |

## Selection

Typical rejection at 1 MHz was measured under different conditions.

| LDO | PSRR | Headroom | Current |
|---|---|---|---|
| TPS7A20 | 40 dB | 1 V | 300 mA |
| TPS7A21 | 50 dB | 1 V | 500 mA |
| TPS7A94 | 51 dB | 0.5 V | 750 mA |
| LT3045 | 76 dB | 2 V | 500 mA |

LT3045IMSE#PBF provides separate OUTS sensing, programmable limiting, load margin and broadband rejection. The table cannot predict ranking at 0.7 V headroom. ADI plot G45 uses 500 mA and 30.1 kΩ RSET at 1 and 2 MHz. Rejection at 1.2, 2.4 and 3.6 MHz with 0.7 V headroom remains unverified.

## Design margins

- Nominal output is 100 µA × 33 kΩ = 3.3 V. Include SET current variation of 98–102 µA, offset and leakage alongside 0.1% resistor tolerance.
- Budget 300 mA per regulator, 1.2 A total. At 0.7 V headroom each pass element dissipates 0.21 W excluding quiescent current. Maximum dropout is 350 mV at 300 mA and 450 mV at 500 mA. Nominal margin at 300 mA is 350 mV before tolerances and sag. Test dropout and rejection separately.
- ILIM at 374 Ω gives about 401 mA using 150 mA·kΩ. Check protection and temperature under fault. Do not use the limit as a sustained operating current.
- Tie EN/UV and PGFB to local 4 V. Leave PG open. Without fast startup, SET charging takes about 2.3 × 33 kΩ × 470 nF = 35.7 ms to 90% and 71 ms to 99%. Verify reset sequencing and signal backfeed during startup and shutdown.
- Require effective COUT ≥10 µF, ESR <20 mΩ and ESL <2 nH. Target effective CIN ≥4.7 µF locally. Four nominal 10 µF inputs add 40 µF to the nominal 44 µF buck output. Retest U2 startup and stability.

## Layout and tests

Join parallel IN and OUT pins within each regulator. Keep the four outputs separate. Sense OUTS at the positive output capacitor pad. Return SET to the quiet negative side near the load. Keep SET short and away from SW and digital lines. Separate high-frequency input and output returns per ADI guidance. Tie EP13 to pin 9 and GND. Keep EF_RTN separate.

1. Substitute dummy loads at 20, 100, 200 and 300 mA, individually and together. Step between 20 and 300 mA and measure temperature, overshoot and recovery. Use actual radios only within their ratings, then test concurrent transmission.
2. Probe local input and output with a short ground spring. Target ≤5 mV peak-to-peak steady ripple at 20 MHz bandwidth. Log load steps and broadband spikes separately.
3. Check actual f, 2f and 3f over 1.00–1.35, 2.00–2.70 and 3.00–4.05 MHz and at nominal 1.2, 2.4 and 3.6 MHz. Use 20 log10(Vin_ac/Vout_ac) for equal units at one frequency. Measure the noise floor first and report a lower bound if output falls below it.
4. For isolated PSRR tests disconnect the branch from U2 and inject a small sine on a controlled 4 V supply. Measure at the pins. Never parallel active supplies. Board measurements include parasitic coupling. An example 50 mV input ripple and 0.5 mV per-harmonic budget require 40 dB rejection.

See ADI pages 3–4, 10, 12–13 and 16–20. ERC cannot verify stability or thermal behavior.

## References

- https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf
- https://www.ti.com/lit/ds/symlink/tps7a20.pdf
- https://www.ti.com/lit/ds/symlink/tps7a21.pdf
- https://www.ti.com/lit/ds/symlink/tps7a94.pdf
- https://www.ti.com/lit/ds/symlink/tps62933.pdf
