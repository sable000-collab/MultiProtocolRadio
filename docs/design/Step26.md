# First prototype · Power and reset checks

**Engineering simulation. No physical measurements yet.** The [review decisions](Review25A.md) retain the Step 25 hardware. Use the [probe map](../Probes26.svg), [coordinates in mm](TestPoints26.csv) and [bench log](Bench26.csv). The map is a top view. Component labels mark landmarks. Ground distances are geometric only. Prefer a local capacitor ground for fast signals if a TP would require a long loop.

![Test points](../Probes26.svg)

## What the calculations change

1. A 200 mA bench limit can disturb startup. In the fast-ramp case C4 alone can draw 187 mA. Adding 21.1 µF at C3 and C5–C7 brings the estimate to 220 mA before U2 starts drawing appreciable current. Use a low limit only as an initial fault screen. An input supply in constant-current mode invalidates ramp and reset timing.
2. U3 has the smallest modeled headroom. At 70 °C copper, 325 mA per feed, high SET voltage and low buck reference, only 141 mV remains beyond the 350 mV dropout allowance before ground return, ripple, offset and transients. Compare TP7–TP9 and TP8–TP9 simultaneously, then repeat at U6 with J3 loaded. A DC reading cannot establish PSRR.
3. The 300 mA digital budget includes J3. With a 100 mA peripheral and 56 mA typical bridge load, 144 mA remains for everything else. At a 150 mA fault threshold this shrinks to 94 mA. Verify the real peripheral cold start and ensure unrelated radios do not reset. [TI specifies 110/130/150 mA at 210 kΩ](https://www.ti.com/lit/ds/symlink/tps2553.pdf), before external resistor tolerance.
4. At 12 V, full load draws about 444 mA at 90% efficiency before overhead. The stress case draws 556 mA at TP4 with 80% efficiency. A source delivering 10.8 V at its own terminals has only 228 mV to spare against the modeled maximum UV start threshold at the divider. Test the cable and jack under actual startup load.

## First power and fault isolation

Use an isolated, current-limited bench source with center positive. Verify jack polarity, component orientation, no shorts and absence of unexpected continuity between EF_RTN and GND before applying power. Disconnect the Pi, J3 and probes that supply target power. Never put a grounded scope clip on EF_RTN. Use only board GND points for single-ended probes. Stop on unexpected heating, persistent current limiting or overvoltage. Disconnect power before changing wiring.

| Order | Observation | Action if unexpected |
|---|---|---|
| 1 | With 12 V absent and rails discharged, use a protected 5 V USB source. TP26 should stay low. Check TP5 and all 3.3 V outputs for sustained voltage or boot. | Disconnect USB if powered. Trace VBUS_RAW, D5, divider and U12/U13 before connecting the Pi. |
| 2 | Remove USB. Screen for faults at 12 V with current limit initially low. If limiting persists, turn off and inspect. Once clear, use 0.8 A as a provisional normal-start limit and check that supply voltage holds. | Capture TP1 and TP2. Distinguish adapter foldback, U1 retries and downstream overload before increasing any limit. |
| 3 | Trigger on TP2. Compare TP4 and TP5. Expect roughly 10.4 ms for a full 0–12 V ramp under nominal conditions, plus separate enable delay. U2 soft-start overlaps the input ramp. | Check for ringing, interrupted rise and repeated starts. Record 10–90% separately from the full ramp. |
| 4 | Measure U3 at TP7/8/9, U4 at 10/11/12, U5 at 13/14/15 and U6 at 16/17/18. Each triplet is input/output/GND. | Compare against [the numerical screen](../../checks/Power26.txt). Investigate a steady low rail or reset chatter before connecting other devices. |
| 5 | TP19 rises about 300 ms after the last valid rail. Observe TP22–25 and the three BOOT nodes. | Check [supervisor timing](Supervisor.md), local reset pulls and the USB guard separately. A floating timer input would select a different delay. |
| 6 | Run the remaining log cases. Use the actual UART rates. For ripple use AC coupling, a short ground spring and 20 MHz bandwidth. Record the instrument floor. | Target ≤5 mV p-p on each local 3.3 V rail in steady operation. Report startup, load-step excursions and broadband spikes separately. |

For a fitted board count existing loads toward each 300 mA limit. Do not add a 300 mA dummy load on top of active devices. Use a controlled load for J3 overload tests, never a direct wire short. Check temperature trends at U1–U6, L2 and R5 under sustained concurrent traffic. Log ambient and elapsed time. Case temperature alone cannot establish junction temperature.

## Reset timing

With valid rails and USB active, GPIO requests pass. USB loss or suspend disables all six requests. A rail fault still asserts reset through U7. On wake, a stale GPIO command may reappear.

```mermaid
sequenceDiagram
    participant P as 12 V and regulators
    participant S as U7 supervisor
    participant G as U27 and U28
    participant R as Radio modules
    P->>S: Last rail crosses recovery threshold
    Note over S: CT pull-ups select 300 ms typical
    S->>R: Release common reset via open drains
    Note over G: VBUS_DET and USB_AWAKE both high
    G->>R: Pass individual RESET and BOOT requests
    Note over G: Suspend or USB removal
    G->>R: Release all six requests
    P->>S: Any monitored rail falls below trip
    S->>R: Assert reset independently of USB
```

## Reproduction and limitations

Run `python3 tools/power26.py` with NumPy and SciPy and `/usr/bin/python3 tools/probes26.py` with KiCad 10 bindings at the repository root. Run the Step 25 reconciliation first. The [output](../../checks/Power26.txt) uses the [Step 14 copper model](Step14.md), [U1 ramp and limit tables](https://www.ti.com/lit/ds/symlink/tps2660.pdf), [U2 reference and soft-start tables](https://www.ti.com/lit/ds/symlink/tps62933f.pdf), and [LT3045 electrical characteristics](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3045.pdf). The ground-current allowance of 25 mA per LDO comes from the 500 mA test point. Another 5 mA is a planning allowance for shared overhead. Thermal numbers estimate loss, not temperature.

The linear model sweeps 32 combinations of source resistance 0.10/0.25 Ω, effective C5–C7 6/20 µF, L1 0.8/1.2 µH, C4 80/120 µF and ESR 15/60 mΩ. C3 is 1 µF and L1 DCR is 6.2 mΩ. It applies a fast U1 slope and a separate 600 mA ideal buck-input load step from equilibrium. The 154 mV largest dip includes source resistance. The step energy in R5 covers only 400 µs. These are sensitivity cases. They omit adapter dynamics, eFuse limiting, control loops, switching, ESL and repeated faults. R5 pulse qualification, actual capacitance and factory review remain open.
