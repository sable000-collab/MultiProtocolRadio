# Step 21 · Powered UART3 expansion

**Harness break from Step 20.** Check continuity before connecting any cable. Pin 1 used to be ground. A strap between pins 1 and 10 now shorts the switched output. Never inject external power on pin 1. Connect peripherals with the 12 V input off. Do not drive signals while either endpoint is unpowered.

## J3 top view

Key toward the antenna edge, stripe on the upper right. The socket mating face is mirrored. The numbering follows the physical connector.

| Left | | | | Right |
|---|---|---|---|---|
| 9 RI | 7 DSR | 5 CTS | 3 RX | 1 +3.3 V OUT |
| 10 GND | 8 DCD | 6 DTR | 4 RTS | 2 TX |

This is a custom 3.3 V logic interface. Only pin 1 changed. It is closest to U29. [All eight paths](../../checks/Checks21.txt) retain their Step 18 lengths and via counts. RI stays connected to U14.7. The series resistors and pull-ups remain unchanged. The switch protects the supply branch only. The signal pins have no powered-off isolation. With only one return conductor, qualify the cable for the actual baud rate and load.

## Circuit

Sheet 11 feeds pin 1 from U6 through the active-high [TPS2553DBVR-1](https://www.ti.com/lit/ds/symlink/tps2553.pdf). EN follows 3V3_DIG. USB disconnect does not remove expansion power. The FAULT output is unused. R112 is 210 kΩ, 1%. TI lists 110 / 130 / 150 mA minimum / typical / maximum current threshold at 210 kΩ. The 100 mA load target includes peripheral consumption, not the trip threshold. Overload first causes current limiting and a persistent fault latches the output off. Remove the fault and cycle external 12 V. This also restarts the radios. Use the -1 suffix. C67 and C68 provide local 100 nF bypass. Check inrush with the real peripheral and cable before increasing capacitance.

Within the existing [300 mA digital design budget](LDO.md), reserve 100 mA for the peripheral. The [CP2108](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf) lists 56 mA typical in normal operation, leaving approximately 144 mA for other loads and margin before accounting for USB pull-up, I/O, indicators, logic and switch consumption. At a 150 mA current limit the corresponding allowance is 94 mA. These are planning values. No guaranteed worst-case bridge current or transient margin is inferred. The nominal incremental U6 dissipation at 100 mA is 70 mW at 4.0 V input.

## Verification

- [ERC](../../checks/ERC21.txt), [DRC and parity](../../checks/Parity21.txt), [pin and component checks](../../checks/J3-21.txt), [ground sampling](../../checks/Returns21.txt) and [geometry](../../checks/After21.txt).
- With USB alone, confirm no powered rails or output at J3. With 12 V alone, measure pin 1 relative to pin 10 at 0, 50 and 100 mA, including the far end of the ribbon.
- Monitor TP17, reset, J3 voltage and input current on cold start and simultaneous radio traffic. Test the actual capacitive load. Confirm short-circuit latch and recovery on a current-limited bench setup. Check that the bridge and radios stay up during the fault before intentional cycling.
- Verify all eight signals at the target cable length, including RI. Check ground shift with load steps. No bench validation has been completed.
