# Independent review decisions · A03

Hardware reviewed at [bd7f202](https://github.com/sable000-collab/MultiProtocolRadio/commit/bd7f20223853e04ee056ec7158de9c990ebadaea). Both reviewers returned CONDITIONAL. Gemini revision 2 supersedes its initial change requests. Neither reviewer independently verified the full native board geometry. The schematic, PCB and assembly mapping remain frozen for the following checks.

| Finding | Prototype decision | Evidence or condition for reopening |
|---|---|---|
| Grok PWR-01, Gemini F-02 | Keep the 12 V front end and 100 nF ramp. | [Step 26](Step26.md) covers power order and input current. Compare actual adapter behavior against [threshold ranges](../../checks/Components25.txt). |
| Grok PWR-02/03, Gemini F-01 | Retain forced PWM and four 374 Ω limits. | Record minimum headroom, rail ripple, temperature and current during concurrent operation. Revisit only affected branches. |
| Grok RF-01, Gemini F-03 | Keep J9. Route temporary debug leads away from J6. | Translating pin 1 to (175, 43.65) mm puts pads 3/4 over R102 and pad 3 over C56. Check mechanical access with the purchased pigtail. Assess interference with cables attached only if used during RF tests. Obtain actual stack before ordering. |
| Gemini F-04/05 | Retain USB detection for a 5 V host. No PD negotiation. | The 5.5 V [D5](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) does not qualify the port for sustained overvoltage. With D5 alone changed to 24 V, 20 V would put 13.65 V on [U12](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), above 6.5 V absolute maximum. Do not apply this fault. A 10 nF divider capacitor adds about 151 µs time constant and delays disconnect. Check TP26 first. |
| Grok SIG-02, Gemini F-06 | Keep the independent guard. | [Reset paths](Step15.md). RESET/BOOT GPIO pairs are 2/3, 6/7 and 10/11. GPIO5 drives the Thread RX indicator. Verify defaults and wake behavior before remote flashing. |
| Gemini F-07 | Keep C35 provisional. | Confirm effective capacitance of CC0603KRX7R6BB225 at 3.3 V before layout release. No evidence for the asserted 35–50% loss. Check C37/39/41 too. Compare [CP2108 figure 6.3](https://www.silabs.com/documents/public/data-sheets/cp2108-datasheet.pdf) with the part curves. |
| Gemini F-08 | Keep UART and boot routing. | Verify actual firmware pin mapping, bootloader polarity and baud rate. Module identity alone cannot establish firmware compatibility. |
| Grok SIG-01, Gemini F-09 | J3 and SWD stay internal. Connect with target power off. | Inspect cable stripe and J3 pin 1. Existing silk marks power and ground. Revisit ESD arrays if exposed wiring or frequent handling is intended. ESD parts alone cannot prevent backfeed through live signal wires. |
| Grok MFG-01/MPN-01, Gemini F-10 | Hold production release. | [CAM questions](CAM22.md), [assembly checks](../../assembly/README.md). Review archive intentionally contains only front plots. Base has 15 DNP positions, six with filtered paste and nine through-hole LEDs. Inspect first article before repeating assembly. |

## Spending priorities

Use the existing Pi, antenna leads, normal regulated 12 V adapter and intended peripherals for functional tests. Borrow a scope and an appropriate probe if needed. Do not buy an RF analyzer solely for first power-up. A working link alone cannot certify impedance. Obtain a fabrication review before paying for a stencil change, changing a package or releasing a batch. Preserve the option to build one fully fitted sample if assembly terms allow.
