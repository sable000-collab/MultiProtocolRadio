# Step 13 · Wired recovery and shared power rails

J7, J8 and J9 replace TP36–TP51. Fit three straight, unshrouded 1×6 male headers for individual female Dupont jumper leads. Pitch is 2.54 mm, nominal post width 0.64 mm and PCB drill 1.00 mm. Select the final pin length and confirm the finished hole and housing clearances before fabrication. The unkeyed headers have a square first pad marked REF.

| Pin | Silkscreen | Function | J7 Zigbee | J8 Thread | J9 Z-Wave |
|---|---|---|---|---|---|
| 1 | REF | Target voltage sense | 3V3_ZB | 3V3_THR | 3V3_ZW |
| 2 | GND | Common return | GND | GND | GND |
| 3 | CLK | SWCLK | U15.8 | U19.8 | U23.13 |
| 4 | DIO | SWDIO | U15.9 | U19.9 | U23.14 |
| 5 | RST | RESETn | U15.31 | U19.31 | U23.1 |
| 6 | SWO | PA03 trace output | U15.10 | U19.10 | U23.15 |

With the U.FL edge at the top, read J7 and J8 left to right and J9 top to bottom. This is a custom pin order. Match each lead by signal name. Do not plug in a standard Arm ribbon cable directly.

## Recovery on completed hardware

1. Disconnect power before connecting leads. Disable probe target power. Connect GND, VTref, SWCLK, SWDIO and open-drain RESETn to one target. Use short leads. Keep the other radios electrically independent. Never tie the three REF pins together.
2. Supply the completed board through J1 only. REF senses the local rail. Do not drive it from the probe. Release bridge reset and boot requests. Verify the supply and supervisor release before connecting the debugger.
3. Identify the device over SWD at a low clock rate. If the application prevents attachment, use a supported connect-under-reset sequence. Check debug access policy before writing. Preserve network data where possible. A locked target may require destructive recovery or may prevent access.
4. Restore the correct board-specific bootloader and application as needed, verify the programmed image and check normal reset and UART operation. Test USB independence and neighboring radio traffic.
5. SWO is optional for recovery. Connect pin 6 for single-wire trace with compatible firmware, pin routing, clock settings and probe support. Validate trace separately. This board does not expose a parallel trace bus.

## Power and scope

U6 and its local components now supply 3V3_DIG from P4V0 in the layout. L5 carries a 5 mm-wide 4 V trunk, a separate digital plane and three isolated radio supply islands. Paired vias connect each 1.85 mm B.Cu branch to the trunk and local input. The four previous inter-block opens have been closed. Keep clear of these branches when routing the remaining circuits. The buck source has yet to be placed. Check distribution loss, startup, ripple and feedback return paths under load before release.

The 16 removed test pads and three new headers reduce the schematic count from 264 to 251. Nine U6-related positions bring the layout to 100 references. All 151 remaining parity entries are missing footprints. Local DRC cannot verify omitted circuitry. No hardware recovery, trace or power tests have been performed.

## References

- [EFR32MG24 data sheet, GPIO.SWV on PA03](https://www.silabs.com/documents/public/data-sheets/efr32mg24-datasheet.pdf)
- [MGM240P module pin assignments](https://www.silabs.com/documents/public/data-sheets/mgm240p-datasheet.pdf)
- [ZGM230S module pin assignments](https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf)
- [BRD4205B debug interface](https://www.silabs.com/documents/public/user-guides/ug510-brd4205b-user-guide.pdf)
