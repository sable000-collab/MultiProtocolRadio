# A03 · Step 33 · Impedance and return paths

**Retain Step 31 copper. Request controlled impedance on the exact production stack.** The nominal straight lines are close to target. The general trace-width tolerance alone can put USB outside the requested band. The proposed stack has not been confirmed for this order. No board, footprint or BOM changes.

[Supplier request](ImpedanceRequest33.md) · [Route checks](../../checks/Routes33.txt) · [265 sampled cross-sections](../../checks/Sections33.csv) · [Solver summary](../../checks/Sweep33.txt) · [128 scenario rows](../../checks/Impedance33.csv)

## Stack reconciliation

[The JLCPCB stack catalog](https://jlcpcb.com/impedance), six-layer option JLC06161H-3313, matches all eleven copper and dielectric thicknesses in the KiCad board. From the top down, copper is 35 / 15.2 / 15.2 / 15.2 / 15.2 / 35 µm and insulation is 99.4 / 550 / 108.8 / 550 / 99.4 µm. The latter uses design Dk 4.1 / 4.6 / 4.16 / 4.6 / 4.1. Sum before mask is 1.5384 mm. The nominal board class is 1.6 mm. L1 sees L2 ground across 3313 prepreg. The solver uses mask Dk 3.8, 15.24 µm above copper and 30.48 µm elsewhere.

[General lamination guidance](https://jlcpcb.com/help/article/multi-layer-pcb-standard-laminated-structures) also lists 1.6 mil finished outer copper for 1 oz. The [older impedance guide](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html) suggests an effective 3.5 mil outer dielectric for 3313. These are separate sensitivity cases. Obtain the actual pressed height and etch profile before changing geometry. Neither the generic board thickness tolerance nor the controlled impedance tolerance specifies the L1–L2 thickness tolerance.

## Actual routes

| Path | Geometry on the saved board | Interpretation |
|---|---|---|
| Zigbee and Thread | 3.565 mm each, 150 µm wide | Straight, no signal vias, local GND nominally 200 µm away |
| Z-Wave | 2.665 + 3.015 mm, 150 µm wide | Two straight copper sections, no signal vias. R103 bridges a separate 1.02 mm pad-center interval. C63/C64 are unpopulated. |
| USB | 170 µm width, 420 µm pitch on the two main runs | 3.61 mm before U13 and 10.11 mm after it. Pair edge gap 250 µm. The connector, ESD and switch escapes differ. |

Lengths include pad centers. They do not represent uniform transmission-line length. The Type-C duplicate contacts branch. Total etched copper is not end-to-end skew. B7 uses two signal vias and a short L3 crossover. The nearest ground via centers are 2.052 and 1.989 mm away. The U13–U14 pair stays on top.

The route checker samples saved ground fill at each centerline and both trace edges at ≤25 µm longitudinal intervals, including L4 under the L3 crossing. It found no missing samples on RF or elsewhere on USB outside the two B7 via clearance regions. This is a geometric check. Return inductance and the switching behavior of U13 are not measured.

Side-pour measurements use 100 µm longitudinal and 5 µm transverse increments out to 1.6 mm. Empty cells mean no zone fill detected within that range. Minus/plus indicate left/right on RF and lower/upper on USB. They exclude discrete pads, vias and routed ground traces. The actual geometry widens near the launches. Only 38 of 101 samples on the downstream USB run have both pours within 5 µm of the intended gaps. The 4 µm model gives 88.43 Ω with both side grounds, 88.66 Ω with one, and 88.88 Ω without them. L2 remains present in all three. The one-sided case is a driven differential estimate and does not address mode conversion. On RF the corresponding two-side and plane-only models give 49.47 and 50.89 Ω. These idealizations are not bounds on the launches.

## Straight-line calculations

| Scenario | RF, Ω | USB differential, Ω |
|---|---:|---:|
| Requested band | 45–55 | 81–99 |
| Nominal, 2 µm mesh | 49.55 | 88.57 |
| 40.64 µm finished copper only | 48.94 | 87.43 |
| 88.9 µm effective prepreg only | 46.66 | 83.69 |
| Narrow study | 45.33–53.36 | 81.10–95.25 |
| Wide study | 41.38–58.35 | 73.12–105.48 |

[JLCPCB capabilities](https://jlcpcb.com/capabilities/Capab) distinguish standard ±10% controlled impedance from generic ±20% trace width. At nominal stack, varying USB width alone from 136 to 204 µm gives 99.31 to 79.40 Ω. Specify both impedances explicitly. Request the cost of coupon data separately.

Each study uses the 16 endpoint combinations of width, dielectric height, Dk (3.9/4.3) and copper (35/40.64 µm). Narrow uses ±10 µm width and ±5% height. Wide uses ±20% width and ±10% height. These are assumptions for sensitivity, not a statistical process model. Width changes preserve center spacing and the outside ground boundary. The low USB result in the narrow study is too close to 81 Ω to infer production margin.

Trial widths of 147 µm RF and 165 µm USB yield 50.03 and 90.04 Ω on the nominal stack. The differences from current artwork are smaller than the assumed process variation. Keep the current design until the supplier can confirm finished dimensions. Do not add serpentine tuning or extend antenna feeds for coupons.

## Verification

Run from the project root with KiCad 10 and a Python environment with NumPy and SciPy.

```sh
/usr/bin/python3 tools/routes33.py
OPENBLAS_NUM_THREADS=1 python3 tools/impedance33.py
```

The solver extracts quasi-static capacitance with dielectric and again in vacuum. It uses odd symmetry for the USB pair and even symmetry for a single RF conductor. Mesh refinement, domain expansion, a full-domain symmetric pair and the earlier Step 11/15 implementations serve as numerical cross-checks. Sensitivity rows use 4 µm near conductors. The 3 to 2 µm nominal changes are below 0.07 Ω. Discretization checks cannot account for trapezoidal etch, weave, loss, solder, finite launches, discontinuities or cable mismatch.

Before ordering, compare the returned stack and coupon geometry with the request. Use a representative coupon for TDR if available. On the sample check USB in both orientations with simultaneous UART traffic. Assess RF launches with suitable calibration and fixtures, keeping antenna matching and channel selection separate. A connector reflection measurement alone cannot isolate a few millimetres of trace.
