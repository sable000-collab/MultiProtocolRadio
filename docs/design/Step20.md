# Step 20 · J3 electrical check and local ground returns

> Historical pinout. From [Step 21](Step21.md), J3 pin 1 supplies 3.3 V. Only pin 10 is ground.

## Service connector

J3 provides eight 3.3 V logic signals and two grounds. It cannot power an accessory. The reference for this header is [J3.csv](../../project/J3.csv). Use an independently powered 3.3 V logic fixture with common ground and keep its drivers disabled while the board is unpowered. Do not draw power from idle-high signals.

| J3 pins | Function at CP2108 | Board components |
|---|---|---|
| 1, 10 | Ground | Direct GND |
| 2, 4, 6 | TX, RTS, DTR outputs | R70, R72, R73 in series, 33 Ω each |
| 3, 5, 7, 8, 9 | RX, CTS, DSR, DCD, RI inputs | R71, R74, R75, R76, R79 to 3V3_DIG, 47 kΩ each |

Each external pull-up contributes about 70 µA when its line is held at zero at nominal supply. That figure excludes chip input currents and internal bias. The output series resistors damp edges. Do not rely on them for sustained shorts or driver contention. The input pull-ups provide no series isolation. There is no supply contact requiring a current limiter. The schematic and BOM remain unchanged.

The [J3 checker](../../tools/j3_check.py) compares the fresh schematic XML and PCB against explicit pin and endpoint sets, and checks fitted resistor values against the BOM. See the [results](../../checks/J3-20.txt).

## Ground stitching

Added 14 ground vias with 0.50 mm lands and 0.25 mm drills. No component or signal trace moved. All 333 ground vias passed the [L2 and L4 annular sampling check](../../checks/Returns20.txt). The 43 radio UART trunk transitions now have a maximum separation of 2.299 mm from a sampled ground via.

Of the [25 previously flagged transitions](../../checks/Transitions20.csv), 22 now meet the 3 mm project screening target. Three near U14 share a nearest GND via at (43.90, 21.30) mm. The local search found no spare location meeting the target and existing clearances on the sampled grid.

| Signal | Distance (mm) |
|---|---:|
| THR_BOOT_RAW_N | 3.442 |
| ZW_RTS_N_SRC | 3.471 |
| ZW_RX_LED | 3.383 |

Keep these three on the layout review list. This geometric screen does not predict emission levels or transient behavior. Retain the existing CP2108 escape routing pending further review. Check USB attach, reset and boot behavior with simultaneous port activity on the prototype.

[ERC](../../checks/ERC20.txt) · [DRC and parity](../../checks/Parity20.txt) · [Connectivity and placement](../../checks/Checks20.txt) · [Geometry](../../checks/After20.txt)
