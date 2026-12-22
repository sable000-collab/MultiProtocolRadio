# Step 09 · Z-Wave 800 US LR

> Historical layout. [Step 13](Step13.md) replaces TP36–TP51 with populated recovery headers J7–J9.

U23 is a ZGM230SB27HGN3 with EFR32ZG23, Secure Vault High, +14 dBm class, internal 50 Ω matching and an RF crystal. The controller image runs on U23 and Z-Wave JS UI runs on the Pi 4.

U4 supplies 3V3_ZW. Place C57/C58 at VREGVDD and C59/C60 at IOVDD. Verify ≥10 µF effective per input after bias, tolerance and temperature using the specific 22 µF MLCC curves. Leave DECOUPLE 18 and VDCDC 24 open. Ground all eight ground pads including 45–48 and RF neighbors 2 and 4.

| Channel | CP2108 | U24 TXU0204 | ZGM230S |
|---|---|---|---|
| TX2 → RX | 16, R48 | 2 → 13 | 22, PA09 |
| RX2 ← TX | 15, R98 | 4 ← 11 | 21, PA08 |
| RTS2 → CTS | 14, R49 | 3 → 12 | 23, PA10 |
| CTS2 ← RTS | 13, R99 | 5 ← 10 | 12, PA00 |
| Global and local RESET | GPIO10, 28 | U10 and U25, open drains | 1, internal pull-up to DVDD |
| BOOT request | GPIO11, 27 | U26, open drain | 10, PB01, proposed |

R35 was removed. Do not pull RESET up to 3.3 V. DTR2 stays at TP35. Release requests at startup and suspend. Start with BRD4205B VCOM mapping at 115200 8N1. Enable flow control only when both ends support it.

## Firmware and assembly gates

1. On BRD4205B or the first sample, verify compatible Gecko Bootloader and Serial API Controller images with PA08/PA09, US_LR and a suitable LF clock. This design has no external SPI flash or LFXO. Firmware is not included.
2. The module ships without a bootloader. Use TP46–51 for VTref, ground, SWCLK, SWDIO, RESETn and SWO. Supply the board through J1. Sense VTref and release debug reset to high impedance. Check PB01 for button conflicts and configure the boot condition. Back up NVM before testing an actual over-the-wire update.
3. Verify controller ID, SDK, capabilities, supported regions and retained region after restart. Include a Mesh node and an LR node on a test network. Check local reset without USB loss, brownout and removal of 12 V with USB present.
4. Check figure 8.4 for the 6.5 mm square SiP. Perimeter pitch 0.50 mm, centers ±2.90 mm, pads 0.35 × 0.25 mm. Four central 0.50 mm squares sit at ±0.45 mm. Target about 80% paste area. Reconcile the suggested 0.10 mm stencil with CP2108. Avoid open vias in pads.

## RF path

U23.3 → C63 shunt → R103 series → C64 shunt → J6 → TE CSH-SGFB-200-UFFR → ANT-916-CW-HWR-SMA. Start with 0 Ω at R103 and both shunts unpopulated. Tune the 0402 network only from complex measurements. No SAW filter, external PA or discrete antenna ESD clamp is fitted. Evaluate accessible SMA protection.

Keep the center feed on L1 over continuous L2 ground without stubs or layer changes. Provide short ground returns at J6 and each shunt, stitching vias, U.FL access and cable strain relief. Keep switching and digital activity away. Use a 50 Ω coupon. Record VNA calibration planes and measure cable loss independently. For load-side measurement remove R103 and account for fixture effects. Never connect an active transmitter directly to a VNA.

Check S11 at 908.4, 912, 916 and 920 MHz with equal orientation. Target ≤−10 dB. Measure output and harmonics into 50 Ω with suitable attenuation. Review regional power, antenna and simultaneous operation conditions. Compare each receiver alone, with each neighbor and with both transmitting, on a desk and wall. Keep test packets, attempts and retries consistent. RF-check.csv contains planned tests only.

## References

- https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf
- https://www.silabs.com/documents/public/user-guides/ug510-brd4205b-user-guide.pdf
- https://docs.silabs.com/z-wave/latest/z-wave-800-series-integration-guide/01-overview
- https://docs.silabs.com/z-wave/8.1.2/z-wave-serial-api-host-app-programming-guide/07-transmission
- https://www.te.com/en/product-ANT-916-CW-HWR-SMA.html
- https://www.te.com/en/product-CSH-SGFB-200-UFFR.html
