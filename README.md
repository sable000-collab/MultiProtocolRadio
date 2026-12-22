# SABLE MultiProtocol Radio

A self-powered USB radio board for Raspberry Pi 4. One CP2108 exposes three independent radio interfaces and a service UART. The external 12 V input is the only power source. USB-C carries data and host detection.

**A03 · Step 12 · Layout in progress.** The board contains 104 of 264 schematic references. Four connections remain open between the local blocks on P4V0 and 3V3_DIG. This count excludes connections to the 160 parts still absent from the board. Do not fabricate this revision.

![Local radio routing](docs/SABLE-A03-RF12.png)

| Port | Function | Module | RF connector |
|---|---|---|---|
| UART0 | Zigbee coordinator | MGM240PB32VNN3 · U15 | J4 |
| UART1 | Thread RCP | MGM240PB32VNN3 · U19 | J5 |
| UART2 | Z-Wave 800 US LR | ZGM230SB27HGN3 · U23 | J6 |
| UART3 | Service port, 3.3 V logic | Keyed 2×5 header | — |

## Working with the board

Open [SABLE-A03-09.kicad_pro](project/SABLE-A03-09.kicad_pro) in KiCad 10 from a full clone. The 09 suffix identifies the schematic revision. The project includes local libraries.

- [PCB](project/SABLE-A03-09.kicad_pcb) · [Schematic](project/SABLE-A03-09.kicad_sch) · [Schematic PDF](docs/design/SABLE-A03-09.pdf) · [BOM](project/BOM.csv) · [Connections](project/Connections.csv)
- [Step 12 and SWD pinout](docs/design/Step12.md) · [Stack and geometry](docs/design/Step11.md) · [Design history](docs/design/)
- [RF review](docs/rf/SABLE-A03-RF10.pdf) · [Offline calculator](docs/rf/SABLE-RF-Lab.html) · [Test matrix](docs/rf/RF-matrix.csv)
- [ERC](checks/ERC12.txt) · [DRC](checks/DRC12.txt) · [Schematic parity](checks/Parity12.txt) · [Connection checks](checks/Checks12.txt)

Earlier documents reflect their original design stages. Use the current KiCad files for placement and pin assignments. Final channel selection, antenna positions and coax routing await tests with reference devices.

## Verification

Run from the repository root on Linux with KiCad 10, system Python with pcbnew and standard KiCad libraries under /usr/share/kicad.

~~~sh
mkdir -p build
kicad-cli sch erc project/SABLE-A03-09.kicad_sch -o build/ERC.txt
kicad-cli sch export netlist --format kicadxml project/SABLE-A03-09.kicad_sch -o build/net.xml
/usr/bin/python3 tools/check_rf.py build/net.xml project
/usr/bin/python3 tools/verify12.py
kicad-cli pcb drc --refill-zones --schematic-parity project/SABLE-A03-09.kicad_pcb -o build/Parity.txt
~~~

Compare the results against the [Step 12 baseline](checks/Parity12.txt). The placement checker covers only the references in Placement12.csv. The impedance model in tools/cpwg.py requires NumPy and SciPy.

## Next step

Place the protected 12 V input, 4 V converter, digital LT3045 and supervisor. Route the shared rails and reserve space for USB-C, CP2108 and the service header.

## Project language

Use English for documentation, design annotations, tools, test records and commit messages. Preserve part numbers, reference designators and net names.
