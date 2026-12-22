# Step 07a · CP2108 quad UART bridge

Sheet 6 uses U14. CP2108.csv covers all 64 pins and EP65. Connections.csv lists electrical connections.

## Power and package

Feed U14 from U6. Join pins 58 and 60 with a short trace. Place C35/C36 there, C37/C38 at pin 24, C39/C40 at pin 39 and C41/C42 at pin 3. VIO pins 24/39 and VSS pins 25/59/EP65 are stacked in the symbol. Ground VSSHD pin 2. Leave 35/36 open. R33 pulls up RESET. Connect U12.4 to U14.61 and U13.3/7 to U14.62/63. VBUS_RAW stays off the power rails.

The local footprint follows Silicon Labs table 5.2. Pitch 0.50 mm, row spacing 8.90 mm and pads 0.30 × 0.85 mm. Ground the 4.25 mm square EP. Use nine 1 mm square paste windows on 1.5 mm centers. A 0.06 mm mask expansion leaves a 0.08 mm web. Confirm fabrication rules and run DRC.

## UART and GPIO

Directions are relative to the bridge. TX drives RX and RTS drives CTS. The _N suffix means active low and _SRC precedes the series resistor. Start with 33 Ω at the driver on each side and check edge quality. Keep TP27–35 inline.

| UART | Channel | TX / RX | RTS / CTS / DTR | GPIO TX / RX | GPIO RESET / BOOT |
|---|---|---|---|---|---|
| 0 | Zigbee | 57 / 56 | 55 / 54 / 53 | 0 / 1 | 2 / 3 |
| 1 | Thread | 49 / 48 | 47 / 46 / 45 | 4 / 5 | 6 / 7 |
| 2 | Z-Wave | 16 / 15 | 14 / 13 / 18 | 8 / 9 | 10 / 11 |
| 3 | Service | 4 / 1 | 6 / 5 / 10 | 12 / 13 | — |

## J3 service header

Use a vertical keyed 3M N2510-6002-RB with a 3M 3473-6600 socket on ten-conductor 1.27 mm ribbon. Header pitch is 2.54 mm. The fixture cable and socket are outside the PCB BOM.

Viewed into the board header from above with the notch toward the antenna edge, pin 1 is upper right. The odd row runs right to left along the notch. The mating socket view is mirrored. Align the red stripe with pin 1 and check continuity. Keying cannot prevent a reversed crimp.

| Odd pins by notch | Even pins |
|---|---|
| 1 +3.3 V OUT (100 mA max) | 2 TX3 |
| 3 RX3 | 4 RTS3 |
| 5 CTS3 | 6 DTR3 |
| 7 DSR3 | 8 DCD3 |
| 9 RI3 | 10 GND |

See J3.csv for directions and resistor values. Pin 1 is the switched output of U29. Pin 10 is the sole return. Never use a cable that joins pins 1 and 10. Check drill sizes and outline against the exact part. J3 uses a custom 3.3 V TTL pinout incompatible with PC COM ports. Inputs lack Ioff isolation. Never drive an unpowered board.

D6/D9 serve Zigbee, D7/D10 Thread, D8/D11 Z-Wave and D13/D14 UART3 via GPIO12/13. D12 near J1 indicates 3V3_DIG. All nine are optional through-hole LEDs, cathode pin 1, DNP by default. Check brightness before fixing the provisional 3 mm and 1 kΩ choices.

## Bring-up

- Configure self-powered mode, unique serial and TX/RX toggle GPIOs. Verify Linux binding by serial and interface number. EEPROM programming remains pending.
- Release reset and boot requests at startup and suspend. Disable RS-485 and clock functions on those GPIOs. Use local open drains across domains and test GPIO support on the target Pi. Automatic flashing remains unverified. Reserve RTS1 for Spinel flow control.
- Begin with Zigbee 115200 and Thread 460800 baud. Match flow control to the images. Check Z-Wave Serial API settings, concurrent traffic, CTS stalls, data loss and USB recovery after loss of 12 V.

See CP2108 Rev. 1.3 sections 3.4, 4, 5.2, 6.3 and 9.

## References

- https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf
