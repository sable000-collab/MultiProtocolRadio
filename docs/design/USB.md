# Step 06 · USB-C device interface

J1 supplies all active circuitry from 12 V. USB shares ground. There is no USB PD. Place GCT USB4105-GF-A J2 on the side edge. Both plug orientations use one data pair. R37/R38 are independent 5.1 kΩ CC pull-downs. Bond the shell to ground at entry. D3–D5 protect data, CC and VBUS. Leave the second D5 channel open.

VBUS_RAW reaches only D5 and R39. At 5 V the R39/R40 divider draws approximately 71.8 µA excluding leakage and presents 3.41 V to U12. CC currents depend on the source. The circuit shares a ground and detects VBUS presence without precise 5 V qualification. Keep VBUS_DIV off the bridge. U12 produces VBUS_DET at TP26. R41 pulls it low when unpowered.

U13 uses the DGS package. S high selects D2, S low selects unused D1 and OE is grounded. Keep the Ioff feature of U12 and U13 in any substitution. Check D± limits relative to U13 VCC during partial brownout.

| Sheet net | Source | CP2108 destination |
|---|---|---|
| VBUS_DET | U12.4, also U13.1 | 61 VBUS |
| USB_DP | U13.3 | 62 D+ |
| USB_DM | U13.7 | 63 D− |

Step 07a resolved the two isolated data labels from Step 06. Configure the bridge as self-powered. Never connect VBUS_RAW to VREGIN.

## Layout and verification

- Join A6/B6 and A7/B7 at J2. Place D3 beside J2 with a short ground return. Route through U13 without stubs at 90 Ω differential using the actual stack. Place C33/C34 by the supply pins. Verify connector fit and edge overhang.
- USB only. After discharge measure TP5, TP17, TP26 and other LDO outputs. Confirm no boot or enumeration. Measure VBUS separately from CC and compare with divider current and leakage.
- 12 V only. Check for backfeed to VBUS with the fixture attached. TP26 must stay low.
- Test both connection orders and plug orientations. Exercise all UARTs, remove 12 V during traffic and capture 3V3_DIG and D± decay. Verify disconnect, recovery and rapid power cycling.

## References

- https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf
- https://gct.co/connector/usb4105
- https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf
- https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf
- https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf
