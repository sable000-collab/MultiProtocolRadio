# SABLE TriLink

A self-powered USB radio board for Raspberry Pi 4. One CP2108 exposes three independent radio interfaces and a service UART. The external 12 V input is the only power source. USB-C carries data and host detection.

**Step 38 · [Claude audit and procurement decisions](docs/design/Step38.md)** · [Original report](Claude/SABLE_TriLink_A03_audit.md). Hardware frozen; procurement and CAM gates open. [Independent audit archive](Claude/README.md).

**Step 37 · [JLCPCB quote package](docs/design/Step37.md)** · [Export and verification](tools/quote37.py). Estimate only.

**Step 36 · [Radio firmware feasibility](docs/design/Step36.md)** · [Source checks](checks/Firmware36.txt). Target builds and hardware verification pending.

**Step 35 · [Independent review decisions](docs/design/Step35.md)** · [Quote comparison](docs/design/Quote35.csv). No hardware changes or production approval.

**Step 34 · [Prototype order review](docs/design/Step34.md)** · [Regression log](checks/Review34.txt). Order on hold pending supplier feedback and independent review.

**Step 33 · [Stack and impedance review](docs/design/Step33.md)** · [Supplier request](docs/design/ImpedanceRequest33.md) · [Numerical checks](checks/Sweep33.txt). Production stack confirmation pending.

**Step 32 · [Assembly mechanics](docs/design/Step32.md)** · [Fixture drawing](docs/Fixture32.svg) · [Clearance checks](checks/Mechanical32.txt). Review only. The finished board remains 372 × 74 mm.

**Step 31 · [CP2108 mask and Z-Wave stencil](docs/design/Step31.md)** · [Step diagram](docs/Stencil31.svg) · [CAM questions](docs/design/CAM22.md). Use the revised board and filtered paste for review.

**Step 30 · [Revised LT3045 returns and R5 review](docs/design/Step30.md)** · [Geometry](checks/Kelvin30.txt) · [R5 stresses](checks/Damper30.txt). Earlier copper previews are historical.

**Step 29 · [Input dips and distributed 4 V loop](docs/design/Step29.md)** · [Results](checks/Power29.txt) · [Bench log](docs/design/Dips29.csv). Retain C4 and C10/C11. Hardware measurements pending.

**Step 28 · [Capacitor selection and power review](docs/design/Step28.md)** · [Bias estimates](assembly/Bias28.csv). C14, C17, C20 and C23 use a dedicated TDK part. Keep the two 22 µF groups separate.

**Step 27 · J1 is Same Sky PJ-102BH, 5.5 × 2.5 mm, 12 V DC center positive.** [Adapter selection and USB checks](docs/design/Step27.md) · [Measurements](docs/design/Adapters27.csv).

**A03 · Steps 25A and 26** · [Review decisions](docs/design/Review25A.md) · [Power and reset](docs/design/Step26.md) · [Probe map](docs/Probes26.svg) · [Bench log](docs/design/Bench26.csv). Fabrication remains on hold.

**A03 · Step 25 · [Component review](docs/design/Step25.md)** · [65 current candidate records](assembly/Review25.csv). Independent reviews received.

**A03 · Step 24 · [Etched front copper](docs/design/Step24.md).** Zigbee, Thread and Z-Wave share one USB connection. The preview uses enhanced contrast.

![SABLE TriLink — © by Sable and Pythagoras 2027](docs/TriLink24.png)

**A03 · Step 23 · [Assembly review](assembly/README.md).** [SMT BOM](assembly/BOM23-review.csv) · [Placement file](assembly/CPL23-review.csv) · [Candidate parts](assembly/Candidates23.csv). Use the filtered stencil workflow to omit DNP options.

**A03 · Step 22 · Fabrication review.** [Gerber measurements and U23 revision](docs/design/Step22.md) · [Open CAM questions](docs/design/CAM22.md). Fabrication is on hold.

Powered UART3 expansion. [Circuit and tests](docs/design/Step21.md) · [Pinout](project/J3.csv) · [Electrical check](checks/J3-22.txt)

**Cable change.** Pin 1 is now a 3.3 V output with a 100 mA design load. Pin 10 is the only ground. Do not connect an earlier harness that grounds pin 1.

UART3 at the lower edge. [Service header and LEDs](docs/design/Step18.md) · [Rotation study](docs/design/Step17.md). Physical cable fit and prototype checks are pending.

[Return paths and assembly review](docs/design/Step16.md) · Confirm CP2108 corner mask webs with the fabricator before ordering.

[USB and SWD control](docs/design/Step15.md) · Hardware gates release all six bridge RESET and BOOT requests on USB disconnect or suspend. The independent supervisor remains active.

[Recovery and trace pinout](docs/design/Step13.md) · J7 Zigbee, J8 Thread and J9 Z-Wave each use a populated 1×6 male header. Pin order is VTref, GND, SWCLK, SWDIO, RESETn, SWO. VTref is sense only.

[Power routing and DC estimates](docs/design/Step14.md) · [Radio layout](docs/SABLE-A03-RF13.png)

![Step 15 USB and control layout](docs/SABLE-A03-USB15.png)

| Port | Function | Module | RF connector |
|---|---|---|---|
| UART0 | Zigbee coordinator | MGM240PB32VNN3 · U15 | J4 |
| UART1 | Thread RCP | MGM240PB32VNN3 · U19 | J5 |
| UART2 | Z-Wave 800 US LR | ZGM230SB27HGN3 · U23 | J6 |
| UART3 | Expansion, 3.3 V logic and power | Keyed 2×5 header | — |

## Working with the board

Open [SABLE-A03-09.kicad_pro](project/SABLE-A03-09.kicad_pro) in KiCad 10 from a full clone. The 09 suffix identifies the schematic revision. The project includes local libraries.

- [PCB](project/SABLE-A03-09.kicad_pcb) · [Schematic](project/SABLE-A03-09.kicad_sch) · [Schematic PDF](docs/design/SABLE-A03-09.pdf) · [BOM](project/BOM.csv) · [Connections](project/Connections.csv)
- [Step 13 and SWD pinout](docs/design/Step13.md) · [Stack and geometry](docs/design/Step11.md) · [Design history](docs/design/)
- [RF review](docs/rf/SABLE-A03-RF10.pdf) · [Offline calculator](docs/rf/SABLE-RF-Lab.html) · [Test matrix](docs/rf/RF-matrix.csv)
- [ERC](checks/ERC22.txt) · [DRC and schematic parity](checks/Parity22.txt) · [Connection checks](checks/Checks22.txt) · [Service port](checks/J3-22.txt)

Earlier documents reflect their original design stages. Use the current KiCad files for placement and pin assignments. Final channel selection, antenna positions and coax routing await tests with reference devices.

## Verification

Run from the repository root on Linux with KiCad 10, system Python with pcbnew and standard KiCad libraries under /usr/share/kicad.

~~~sh
mkdir -p build
kicad-cli sch erc project/SABLE-A03-09.kicad_sch -o build/ERC.txt
kicad-cli sch export netlist --format kicadxml project/SABLE-A03-09.kicad_sch -o build/net.xml
/usr/bin/python3 tools/check_rf.py build/net.xml project
/usr/bin/python3 tools/j3_check.py build/net.xml
/usr/bin/python3 tools/verify18.py
/usr/bin/python3 tools/service18.py
/usr/bin/python3 tools/uart3_compare.py
/usr/bin/python3 tools/audit16.py
/usr/bin/python3 tools/returns19.py
python3 tools/drop14.py
python3 tools/usb_pair.py
kicad-cli pcb drc --refill-zones --schematic-parity project/SABLE-A03-09.kicad_pcb -o build/Parity.txt
kicad-cli pcb export gerbers -l F.Mask,F.Paste,F.Cu --no-protel-ext -o build/g22 project/SABLE-A03-09.kicad_pcb
python3 tools/dfm22.py build/g22
/usr/bin/python3 tools/assembly23.py
python3 tools/dfm22.py build/assembly23
~~~

Compare the results against the [Step 22 board](checks/Parity22.txt). The placement checker covers only the references in Placement21.csv. The impedance models require NumPy and SciPy.

## Next step

Follow the [Step 38 release gates](docs/design/Step38.md): monitor component availability, confirm any owner-fit parts, obtain CAM/assembler responses, and build and inspect the [radio profiles](docs/design/Step36.md). Antenna evidence is pending. Do not release manufacturing files before owner approval.

## Project language

Use English for documentation, design annotations, tools, test records and commit messages. Preserve part numbers, reference designators and net names.
