# Step 08 · Zigbee and Thread

> Historical layout. [Step 13](Step13.md) replaces TP36–TP51 with populated recovery headers J7–J9.

| Circuit | Zigbee, UART0 | Thread, UART1 |
|---|---|---|
| Module, RF, position | U15, J4, right | U19, J5, left |
| Supply | U5, 3V3_ZB | U3, 3V3_THR |
| Buffer UART | U16 | U20 |
| RESET, BOOT requests | U17, U18 | U21, U22 |
| TX/RX module PA05/PA06 | R81/R80 fit | R90/R89 fit |
| TX/RX module PC01/PC02 | R83/R82 DNP | R92/R91 DNP |
| VTref, GND, SWCLK, SWDIO, RESETn | TP36–40 in order | TP41–45 in order |

Fit only one resistor pair per module. The default PA pair follows Silicon Labs figure 5.1. The optional PC pair accommodates an alternative SONOFF Dongle Plus MG24 style UART. Switching to PC loses direct access to a PA bootloader. Confirm SWD recovery first. Matching TX/RX alone does not establish third-party image compatibility with the bootloader, memory, clock, RF path or flow control.

## Connections and bring-up

- U14 TX → A1 → B1Y → PA06 and U14 RTS → A2 → B2Y → PA08. PA05 → B3 → A3Y → U14 RX and PA07 → B4 → A4Y → U14 CTS. Place the dual-supply TXU0204 by the radio with OE on 3V3_DIG and 33 Ω return resistors at A3Y/A4Y. Check signal current and reset behavior with each rail removed.
- R34 and R36 were removed. Pin 31 RESETn has an internal DVDD pull-up. Use open drains only, including the debugger. U9/U11 provide global reset. U17/U21 provide independent bridge resets. Release GPIO2/3 and GPIO6/7 during normal operation and USB suspend. DTR0/1 remain on TP29/32. Keep RTS for flow control.
- PC00 is a proposed active-low Gecko Bootloader input. Identify the device and loader via SWD first. Use VTref for sensing only. Hold BOOT_N low, pulse RESETn low, release RESETn and release BOOT_N after sampling. Test each channel with its neighbor active. Verify Pi GPIO access and flasher support.
- Start with 115200 baud NCP and 460800 baud RCP if the firmware agrees. Verify Thread hardware flow control at both ends and measure CTS response. Check rail droop, ripple and errors under simultaneous TX. Repeat the USB-only power test.

## Layout

Step 11 supersedes the draft pad offsets. Use the RF-pin footprint without an integrated antenna keepout. Body 12.9 × 15 mm, pitch 1 mm, row spacing 11.3 mm and pads 0.6 × 2.4 mm. Route RFOUT 33 to U.FL as a short 50 Ω grounded coplanar line with a solid reference and local ground vias. The vendor test board uses 1.84 mm. Provide local 22 µF and 100 nF at VDD in addition to the LDO capacitors. Check removable SMA and antenna conditions before release. MGM240P.csv lists all 72 module pins.

## References

- https://www.silabs.com/documents/public/data-sheets/mgm240p-datasheet.pdf
- https://www.ti.com/lit/ds/symlink/txu0204.pdf
- https://assets.nexperia.com/documents/data-sheet/74LVC1G07.pdf
- https://community.home-assistant.io/t/itead-s-new-sonoff-dongle-plus-mg24-based-on-silicon-labs-efr32mg24-radio-microcontroller-soc-has-now-been-launched/926690/8
