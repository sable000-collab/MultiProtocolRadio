# A03 · Step 15 · USB, bridge and recovery control

![USB, bridge and control routing](../SABLE-A03-USB15.png)

All 263 schematic references are placed, including DNP positions. The eight mechanical holes are additional board items. KiCad 10 reports no ERC or DRC violations, opens or schematic parity differences. This is an engineering layout for review. Assembly, host configuration, EMC, hot-plug and recovery behavior still require testing.

## What controls RESET and BOOT

The 12 V jack powers U14 even with USB unplugged. RTS0–2 feed UART flow control. DTR0–2 end at TP29, TP32 and TP35. Neither path directly asserts a radio reset. The six active-low GPIO requests previously reached local open-drain stages directly. A pull-up alone cannot override a driven low.

[Sheet 10](../../project/Guard.kicad_sch) inserts U27 and U28, both SN74LVC126APWR. U27 pin 1 sees VBUS_DET from U12, with R41 pulling down. U27 pin 2 sees U14 pin 19 (/SUSPEND), with a 10 kΩ reset bias to ground at R104. When VBUS_DET is low the first output floats and R105 pulls REQ_EN low. Otherwise REQ_EN follows /SUSPEND. This is a hardware enable for the six control outputs. It does not disconnect UART data, interrupt power or provide galvanic isolation.

| VBUS_DET | /SUSPEND | REQ_EN | Effect with stable local rails |
|---|---|---|---|
| 0 | Either | 0 | All six requests released, even for a stuck-low bridge command |
| 1 | 0 | 0 | Same behavior during suspend or bridge reset |
| 1 | 1 | 1 | GPIO commands pass through to local open drains |

R57–R62 pull up the raw signals. R106–R111 pull up the six buffer outputs when disabled. U28 pins 1 and 2 are grounded and pin 3 is unused. C65/C66 bypass the two packages. The supervisor independently holds RESET low on a rail fault. USB presence alone does not imply that a programming tool is active. A stale low can return on resume. Configure GPIO defaults and suspend states high and test reconnect before allowing unattended flashing.

| Target | U14 reset / boot | U27 reset / U28 boot input → output | Local open drains | Probe reset |
|---|---|---|---|---|
| Zigbee | 38 / 37 | 5 → 6 | U17 / U18 | J7.5 |
| Thread | 32 / 31 | 9 → 8 | U21 / U22 | J8.5 |
| Z-Wave | 28 / 27 | 12 → 11 | U25 / U26 | J9.5 |

## Layout and verification limits

- J2 faces the left edge. VBUS_RAW is restricted to J2, D5 and R39. The divider takes about 72 µA at 5 V. CC terminations, protection leakage and signal detection still draw current. No rail is sourced by VBUS. See [USB checks](USB.md).
- The local USB4105 footprint shortens the four overlapping outer ground contacts by 0.08 mm on the locator side, keeping the opposite edge fixed. Check wetting and alignment against the GCT drawing and a physical sample. The CP2108 corner lands have a 0.1768 mm diagonal clearance. A pad-to-pad rule scoped to U14 sets a 0.175 mm floor. Confirm solder mask webs and exposed-pad stencil with the assembler.
- A 170 µm wide straight pair at 250 µm gap over L2 models at about 88.5 Ω differential with 250 µm lateral copper clearance. The [odd-mode model](../../tools/usb_pair.py) excludes launches, package parasitics, changing gaps, vias and actual laminate tolerances. The J2 B7 crossover has two vias. The U13–U14 pair stays on L1. Check both orientations and request the fabricator's 90 Ω geometry before release.
- J3 uses the [custom keyed pinout](Bridge.md). Keep external UART3 drivers off without local power. All nine through-hole LEDs are DNP. Review return paths and stubs before release, especially the roughly 330 mm Zigbee UART routes. Check edge quality at receivers with the initial 33 Ω source resistors.

## Bench acceptance

1. Start from the [SWD header procedure](Step13.md). With USB disconnected and 12 V off, connect the probe with target power disabled. Apply 12 V. Confirm local rails and ALL_OK, then check TP26, R105.1 and U14.19 low. Check J7.5, J8.5 and J9.5 high with the probe released, plus the local BOOT nodes R88.2, R97.2 and R102.2. Verify SWD attach and connect-under-reset on each target.
2. With valid rails and USB active, exercise DTR and RTS without changing GPIO. Scope RESET and BOOT for unintended pulses. Command each GPIO low individually, suspend or remove USB and confirm release even with a low raw request. Check neighboring channels, stale state on resume and power sequencing. Use a scope to capture transients.
3. Exercise the independent supervisor path under a controlled rail dip. Confirm a valid reset is still possible without USB. With USB alone check every rail for back-power. Check the host with concurrent traffic and verify actual bootloader entry separately.

## Primary references

[CP2108 suspend behavior, page 23](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf) · [SN74LVC126A function table 7-1](https://www.ti.com/lit/ds/symlink/sn74lvc126a.pdf) · [GCT USB4105](https://gct.co/connector/usb4105)
