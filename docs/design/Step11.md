# Step 11 · Initial RF layout

The 372 × 74 mm board uses a lower-left origin and positive Y upward for placement exports. J4–J6 are board connectors. Final antenna and cable positions remain open.

## Corrected MGM240P footprint

Use MGM240P_RF_R14, replacing the draft. In KiCad local coordinates with positive Y downward, pads 1 and 36 sit at −6.80 mm, pads 14 and 23 at +6.20 mm and the bottom row at +6.70 mm. The 1.25 mm dimension locates the horizontal antenna keepout boundary. Omit this keepout on the RF-pin version. With +90° rotation, RFOUT 33 is 3.80 mm left of center. Centers at X 24.80 and 354.80 mm retain 1.84 mm copper gaps. ZGM230S agrees with figure 8.4. The 0.141 mm diagonal corner clearance has a 0.13 mm minimum rule for U23 pad pairs. Review mask and paste separately.

## Stack and impedance

JLC06161H-3313, nominal 1.6 mm. The modeled sum excluding mask is 1.5384 mm. Outer copper 35 µm, inner copper 15.2 µm. Dielectrics from top to bottom measure 99.4 / 550 / 108.8 / 550 / 99.4 µm. L1 RF and local ground, L2 ground, L3 UART, L4 ground, L5 power, L6 slow signals. Ground vias use 0.50 mm pads and 0.25 mm drills.

The grounded coplanar model uses rectangular 150 µm traces, 200 µm gaps, Dk 4.1 and mask Dk 3.8 with 15.24 µm over copper and 30.48 µm over substrate. tools/cpwg.py solves half the symmetric electrostatic cross-section using finite volumes for air and the dielectric stack. checks/impedance.txt records convergence and ±10% dielectric thickness scenarios, not factory tolerances. Confirm the stack for this board size, etch, losses, finite grounds, pads and launches with the fabricator and a coupon. Tune width and gap together.

## Historical scope

Step 11 placed 17 of 264 references plus eight mechanical holes. Local DRC could not cover omitted circuits. Step 12 supersedes these counts and placement data. No manufacturing release has been issued.

## References

- https://www.silabs.com/documents/public/data-sheets/mgm240p-datasheet.pdf#page=49
- https://www.silabs.com/documents/public/data-sheets/zgm230s-datasheet.pdf#page=44
- https://jlcpcb.com/impedance
