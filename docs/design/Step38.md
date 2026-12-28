# A03 · Step 38 · Claude audit and procurement strategy

**2026-12-28 · CONDITIONAL · Hardware frozen. No order or production release.**

Claude independently reviewed the blind audit package, hardware snapshot `5b5c380fca373a9179cfc232dd0cf3c0be953b09`, and Step 37 export baseline `7574833c580281c853616027481f06cf6d9dcb62`. The [original report](../../Claude/SABLE_TriLink_A03_audit.md) is preserved verbatim in its original language (Russian) as external evidence; project decisions remain in English. SHA-256: `37da577e51d1a20c7772ad5be02e3d285ad8cc1f4097e7649bc424eab6d5f7e2`.

The reviewer found no P0/P1 defects, nine P2 and six P3 findings. Reported checks: 62 manifest entries, 272 nets, 1586 segments, 657 vias, 41 zones, six copper layers, 706 round plated holes, four plated slots, ten NPTH, and 212 SMT BOM/CPL positions. These are independent file checks, not new KiCad ERC/DRC runs or physical validation. They complement [Step 35](Step35.md) (Grok/Gemini), not supersede it. The report did not use the complete current project history. No finding presently justifies an unconditional copper change.

## Finding dispositions

IDs below refer to Claude only; Step 35 uses a separate numbering scheme.

| ID | Severity | Disposition / closure evidence |
|---|---|---|
| F-01 | P2 | Coexistence is a known design constraint, accepted for prototype evaluation. The estimated 15–21 dB excess interference assumes +20 dBm, antenna gains and a 330 mm antenna separation; module spacing is not actual antenna spacing. No reroute. Measure each link alone and both concurrently, across actual cable/antenna positions, channel separation, power settings and representative weak endpoints, using reference devices and the [RF matrix](../rf/RF-matrix.csv). Select final settings from results. |
| F-02 | P2 | Initial SWD commissioning and CP2108 configuration are required. Follow [Step 36](Step36.md): verify self-powered descriptor, unique serial and interface enumeration, GPIO idle-high/released state and no alternate clock functions, actual Linux GPIO mapping, PC00/PB01 loader entry, U23 PA08/PA09 loader override and signed target binaries. Do not assert open-drain settings until compatible with actual circuit and bridge configuration. Test independent serial updates, USB absence/suspend and SWD recovery. Acceptance proposed by Claude: 20/20 cycles per channel without resetting other radios. Full builds and tests remain open. |
| F-03 | P2 | U13 exact TS3USB30EDGSR (DGS/VSSOP) remains preferred. Claude reports contradictory TI documentation; lifecycle/availability not independently reconfirmed by this step. Owner can source locally and hand-install. Obtain/confirm sufficient exact parts plus reasonable spares before release; no RSW substitution on this footprint. |
| F-04 | P2 | Retain RF pad geometry and continuous reference plane. One-dimensional launch model is not measured S11. Evaluate with an appropriate calibrated passive launch fixture or identifiable RF reference plane; do not drive a live transmitter with a VNA. Proposed target S11 ≤ −10 dB across selected 2.4 GHz channels, subject to test definition. Consider a plane cutout or matching provision only with actual evidence. |
| F-05 | P2 | ENIG and 100 µm paste stencil at U23 are already project requirements in Steps 31/35/37, although not evident to reviewer. Prefer stepped 100/125 µm or 100/120 µm if economical and supported; flat 100 µm is an alternative only after assembler confirms suitable paste volumes elsewhere. Preserve filtered DNP apertures. Confirm SPI/inspection and X-ray coverage of hidden joints. |
| F-06 | P2 | Owner confirms antennas arrived; photos and supplier documents pending. Actual ordered 2.4 GHz TE L9000020-01 (two channels), sub-GHz ANT-916-CW-HWR-SMA and CSH-SGFB-200-UFFR pigtails. Claude referenced ANT-2.4-CW-HWR, not the actual ordered 2.4 GHz model; do not apply its 3.2 dBi to this installation. Verify labels/actual models, gain, type, connector, cable loss, module approval conditions, USA region and applicable regulatory/exposure limits before radiating. No compliance claim. |
| F-07 | P2 | Supplier confirmation pending: JLC06161H-3313 or reviewed equivalent, pressed dimensions, copper and 50/90 Ω ±10% predictions; review modifications before tool release. [Step 33](Step33.md) and [request](ImpedanceRequest33.md). |
| F-08 | P2 | Keep 4 V buck components. Scope startup and relevant load steps; [Step 29](Step29.md) remains the governing uncertainty. A clean transient alone does not establish loop margin. |
| F-09 | P2 | Solid-ground THT connections retained. Ask for supported ground soldering/preheat method and inspect wetting/hole fill; owner may manually assemble J1/J3/J7–J9. Follow component thermal limits and supported fixture. No thermal relief change without demonstrated need. |
| F-10 | P3 | Verify all LT3045 SET resistors R11/R13/R15/R17 (nominal 33 kΩ), continuity and correct assembly before first power. Interpret in-circuit measurements with capacitance settled. Measure each rail for overvoltage during staged startup; supervisor alone does not protect against overvoltage. |
| F-11 | P3 | J3 remains 100 mA design load, internal peripheral only. Claude suggests ≤47 µF external load capacitance as a provisional test point, not a qualified limit. Test controlled capacitive loads and supply dips, latch-off recovery and absence of reverse feed; no externally energized J3.1 or direct wire short. |
| F-12 | P3 | Common ALL_OK reset is intentional; a failed rail resets the bridge and all radios. Document and verify controlled brownout/recovery per Steps 26/29; do not forcibly short rails. |
| F-13 | P3 | Ask assembler whether process-rail fiducials suffice for this long PCB; do not add local fiducials without feedback. |
| F-14 | P3 | Keep J3 as a short internal service harness (3.3 V TTL, not external ESD-rated). USB is data/host detection only. No claim of survival of abnormal sustained VBUS overvoltage; do not inject 9–20 V into USB. |
| F-15 | P3 | Ask CAM about merging nonfunctional narrow U.FL mask slivers, only with reviewed artwork. Preserve U14 nominal 110 µm mask web and pad exposure; see Step 35. |

## Owner-approved procurement approach

- Owner continues monitoring JLCPCB stock and will identify a suitable low-shortage window. Availability changes; no fixed shortage list is asserted current.
- Keep baseline manufacturer MPNs and footprints. Compare exact specifications before any proposed equivalent, especially precision/tolerance/TCR resistors, high-bias capacitors, power and RF parts. No automatic substitutions.
- For selected unavailable components, compare waiting, an approved equivalent, and authorized local sourcing of the exact part followed by manual installation. U13 is the first explicit candidate. U1 TPS26600PWPR remains the preferred input protection device; its intermittent shortage alone does not justify a weaker protection design. Exposed-pad, fine-pitch and RF modules require suitably qualified soldering and inspection; manual installation is not a blanket approval.
- For each accepted local part record reference(s), original/actual MPN, supplier and lot, quantity (including spare), package/polarity, assembly process and inspection/test. Confirm availability in hand or reserved before order. Mark the selected references as owner-fit in the **order-specific** BOM/CPL (omit only those positions from PCBA); retain full engineering BOM and original pad geometry. Confirm paste treatment, rework access and assembly notes with the factory. Recheck variant BOM/CPL/DNP parity. Do not silently convert engineering FIT positions into permanent DNPs.
- Baseline quote remains five bare boards with two top-side assemblies, subject to final review. No purchase decision, part reservation or factory submission was made in Step 38.

## Release and bring-up gates

1. Confirm U13 and all other required components or approved owner-fit plan; reconcile the actual assembly quote and order-specific files.
2. Obtain CAM/assembler answers on actual stack and impedance, solder mask, ENIG, 100 µm U23 stencil region, stencil volumes/inspection, support rails and removal, through-hole soldering, fiducials and orientation. See [CAM22](CAM22.md), [Step 32](Step32.md) and [Step 37](Step37.md).
3. Complete firmware target-build evidence and owner approval before release per Step 36.
4. Verify received antennas and legal operating conditions before RF tests; choose antenna locations/channels by measurement, not by board spacing assumption.
5. First article: inspect and test using [Step 26](Step26.md), [Step 29](Step29.md), [Step 30](Step30.md), Step 35 and Step 36 as controlling plans. Claude's 18-step checklist is supplemental, not a replacement: start with low-current fault screening then provisional 0.8 A normal startup; do not bypass U1 or ground EF_RTN; U1 FLT is unrouted (observe input current and TP1/TP2/TP4 instead); evaluate R5 actual discharge/recharge, never inject ideal clamp; retain 20 MHz rail-ripple measurement target, power-order/suspend/SWD tests, controlled J3 loads, and RF coexistence tests. Do not deliberately flex assembled boards or apply arbitrary destructive stresses.
6. Owner authorizes manufacture only after the pre-order gates are reviewed. No measurements or supply commitments are claimed here.

**Conclusion:** the three independent reviewers support conditional prototype evaluation. Keep A03 hardware and manufacturing exports frozen while resolving supply, process, commissioning and test prerequisites.
