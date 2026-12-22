# Step 27 · External 12 V and USB power boundaries

**J1 is Same Sky PJ-102BH. Use a regulated 12 V DC supply, center positive, with a 5.5 × 2.5 mm barrel plug.** Use the same adapter throughout the first radio comparisons. The [manual assembly list](../../assembly/THT23.csv) covers J1. The SMT order is unaffected.

## Choosing an existing supply

[Seagate](https://www.seagate.com/support/kb/power-adapter-specifications-for-seagate-products/) lists this plug and 12 V / 2 A for several desktop models. Check the actual adapter label, cable condition, plug and output polarity. Do not infer fit or ripple from the brand. Set aside units with damaged insulation, loose contacts or unknown output. Leave the mains enclosure closed.

1. Shortlist two or three matching adapters. Prefer 2 A units if available. Check the unloaded DC output and center polarity before plugging into the board. Verify fit and continuity on an unpowered jack sample. With a matching plug inserted, the positive center reaches J1.1 and F1, the sleeve reaches J1.2 and GND, and J1.3 remains unused on the board.
2. If an electronic load is available, compare 0.1, 0.6 and 0.8 A on the low-voltage output, including a step between light and heavy loads. The [power estimate](../../checks/Power26.txt) gives 0.556 A at 12 V with overhead and 80% conversion efficiency. The 0.8 A point adds margin. Use 11.4–12.6 V steady as a preferred selection window for this project. Check startup and load release for excursions. A higher adapter current rating does not program the board current.
3. If no load is available, screen the label, fit and unloaded voltage first. Use the [current-limited first-power procedure](Step26.md) before comparing adapters on a known working board. For each candidate record TP1 under the same traffic and J3 load. Reject repeated restarts, loose plugs and voltage excursions that trigger protection.
4. For ripple comparison use the same probe, short ground connection, coupling, timebase and 20 MHz bandwidth for every unit. Record the floor first. Check DC sag separately with DC coupling. Prefer the lowest repeatable noise on TP8/11/14/17 under concurrent traffic. The 5 mV p-p goal applies to those local rails. Keep the input ripple measurement separate. A multimeter cannot establish that goal. [Scope technique](https://download.tek.com/document/Voltage%20on%20Power%20Supplies_App-Note_51W-60161-3.pdf).

[Comparison sheet](Adapters27.csv) · [Test points](../Probes26.svg). Unmeasured fields stay blank.

## Mechanical revision

The [PJ-102BH drawing, page 2](https://www.sameskydevices.com/product/resource/pj-102bh.pdf) uses three 1.60 mm holes. On the rotated board the pin centers in mm are (359,16.5), (365,16.5) and (362,21.2), with origin at the lower left. Copper, drills, routing and outline are unchanged. The old 2.0 mm center-pin STEP reference was removed. The new footprint currently has no linked 3D body. Confirm full plug seating on the sample. Historical placement snapshots prior to Placement21 are superseded.

## USB checks

The [native board check](../../tools/usb27.py) verifies exact VBUS and data endpoints, CC termination, local supplies, unused switch ports and J1 geometry. Run with KiCad 10 using `/usr/bin/python3 tools/usb27.py`. See [results](../../checks/USB27.txt).

- VBUS_RAW ends at D5 and R39. R39/R40 draw about 72 µA at 5 V. CC termination and leakage are separate. VBUS powers no operating rail. Grounds are shared.
- With ±1% resistors and a ±5 µA input-current sensitivity sweep, the 4.4 V case gives at least 2.908 V. The [U12 data sheet](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) lists positive threshold maxima of 1.92 V at 3 V and 2.74 V at 4.5 V. Use the larger value as a screening proxy only. The input-current test conditions are at endpoints. Intermediate thresholds and leakage need verification. With an unplugged cable R40 alone limits a 5 µA source to 0.240 V before other leakage.
- Retain the divider without an additional 10 nF. That capacitor would add about 151 µs with VBUS driven and 475 µs with an open source, before cable capacitance. Revisit only if TP26 chatters. Keep [D5](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) for ESD on a normal 5 V host. No PD negotiation or sustained overvoltage rating. Never inject a higher VBUS voltage for this test.
- With stable 12 V and no USB, TP26 selects unused D1 and releases all bridge reset requests. With USB only, verify no enumeration or sustained rail rise. Check the reverse direction with a disconnected host and a VBUS breakout. Record actual leakage separately from intentional detection current.

## Open test before sustained use

[U13 TS3USB30E, absolute maximum and recommended operating conditions](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) has different D± limits at zero supply and at positive supply. At zero, powered-off leakage is specified under defined conditions. Above zero the absolute maximum is VCC + 0.3 V and the operating signal range is 0 to VCC. A hypothetical host high of 3.3 V reaches the absolute limit at a falling 3.0 V rail. Normal operation of the switch requires at least 2.7 V. The supervisor resets the bridge but cannot directly stop the host driving the connector side. The static checks cannot demonstrate safe decay.

On a protected test host, capture D+ and D− at the connector side of U13 with short, low-capacitance probes, local VCC at C34, and TP22 during loss of 12 V under traffic. Trigger on the falling digital rail, then check the opposite order and rapid restart. Check each data voltage relative to instantaneous VCC, host disconnect time and rail decay. Stop if a data line exceeds VCC + 0.3 V at positive VCC, if the rail stays up or if the host reports a fault. Reassess U13 before use if limits are exceeded. Until measured, remove USB first when deliberately powering down. No claim of guaranteed transient isolation.

[ERC](../../checks/ERC27.txt) · [DRC and parity](../../checks/Parity27.txt) · [Assembly](../../checks/Assembly27.txt). Fabrication review remains open.
