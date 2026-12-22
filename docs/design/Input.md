# Step 02 · Protected 12 V input

Sheet 1 feeds the filter and buck converter on sheet 2. Verify the connector, pin assignments and footprints against the parts in hand before fabrication.

1. Place center-positive J1 (Same Sky PJ-102BH for a 5.5 × 2.5 mm plug) on the right edge. Check that pins 1 and 2 reach the center and sleeve with the plug inserted. Leave pin 3 open. Use a mains-isolated, current-limited adapter. USB shares ground. Never strap the adapter positive terminal to USB ground.
2. Fit a single-use 1.5 A fuse F1 ahead of bidirectional TVS D1. TP1 is downstream of F1. Target at least 1 µF effective capacitance at C1 under 12 V bias. Check the adapter short-circuit current, fuse clearing time and D1 energy together. D1 handles transients. The board does not accept a continuous 24–60 V input.
3. Use TPS26600PWPR for U1. Connect both IN and both OUT pins. Leave internally pulled-up SHDN open and tie MODE to EF_RTN for automatic retry. Keep EP17 and pin 8 on a dedicated EF_RTN island. Clear its vias from all other planes. Pin 9 goes to GND. Never bridge EF_RTN to GND with a jumper or oscilloscope clip.
4. Wire VIN_FUSED → R1 → UVLO → R2 → OVP → R3 → EF_RTN. The nominal 1.19/1.10 V thresholds give 10.08 V startup, 9.31 V undervoltage shutdown, 14.75 V overvoltage shutdown and 13.64 V recovery before tolerances and leakage. R4 sets 1 A. C2 at 100 nF gives an estimated 10.4 ms rise to 12 V before delay or current limiting.
5. Place D2 close to the output, cathode to P12_PROT and anode to GND. Measure TP2 against TP3.
6. Check U1 thermal pad geometry, hot-plug overshoot at P12_PROT and buck input margin under load. For initial bring-up disconnect the Pi and radios. Use a current-limited bench supply, sweep 0 → 16 → 0 V slowly, then check loaded startup.

See TI tables 7.3 and 7.5 and sections 9–12.

## References

- https://www.ti.com/lit/ds/symlink/tps2660.pdf
- https://www.sameskydevices.com/product/resource/pj-102bh.pdf
- https://www.st.com/en/protections-and-emi-filters/smbj24ca.html
- https://www.digikey.com/en/products/detail/littelfuse-inc/046601-5NRHF/3306954
