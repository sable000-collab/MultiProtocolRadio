# Step 05 · Rail supervision and reset

| U7 input | Rail | Buffer | Output | Test point |
|---|---|---|---|---|
| 10 | 3V3_DIG | U8 | RST_USB_N | TP22 |
| 9 | 3V3_THR | U9 | RST_THR_N | TP23 |
| 8 | 3V3_ZW | U10 | RST_ZW_N | TP24 |
| 7 | 3V3_ZB | U11 | RST_ZB_N | TP25 |

U7 runs from P4V0. The 13.3 kΩ / 2.00 kΩ dividers set falling thresholds at 0.400 × 7.65 = 3.060 V. With 396–404 mV thresholds, 0.1% resistors and ±25 nA input current the estimate is 3.024–3.096 V before resistor drift and trace loss. Typical recovery is near 3.087 V. Sense at each load. The 1 nF filter has a 1.74 µs time constant and may miss short dips.

Wire all four open-drain outputs together. Do not substitute the push-pull TPS386040. Each timer releases 225–375 ms after recovery, typically 300 ms. The last timer releases all buffers. Ground SENSE4H. Output overvoltage is not monitored. Leave WDO open.

TP19 ALL_OK reaches about 3.64 V with P4V0 at 4 V. Connect only to tolerant U8–U11 inputs. Momentarily short TP20 to TP21 for global reset. MR pulls the common line low through channel one. Each TP22–25 reset line has a 4.7 kΩ local pull-up at this design stage. Step 09 removes R35 for Z-Wave. Use independent open drains for flashing so a local radio reset leaves USB running.

## Before release

- Check RGP20 geometry, mask, stencil and grounded exposed pad against TI and assembly rules.
- Capture P4V0, LDO output, TP19 and local reset during startup, individual rail faults, rapid cycling and loss of 12 V with USB attached.
- Check SENSE limits during P4V0 decay and device POR behavior below 1.65 V buffer supply.
- Verify reset capacitance and pull-ups with actual loads. Test UART, GPIO and VBUS for backfeed and confirm USB survives local resets.

## References

- https://www.ti.com/lit/ds/symlink/tps386000.pdf
- https://assets.nexperia.com/documents/data-sheet/74LVC1G07.pdf
