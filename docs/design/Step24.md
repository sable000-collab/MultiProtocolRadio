# SABLE TriLink · A03 step 24

TriLink names the three independent radio links for Zigbee, Thread and Z-Wave. The three groups of arcs surround a shared center representing the USB connection. UART3 remains available for expansion.

![SABLE TriLink and the line © by Sable and Pythagoras 2027](../TriLink24.png)

## Board implementation

The 94 × 18 mm chamfered plate occupies x = 214–308 mm, y = 45–63 mm measured from the lower left between Z-Wave and Zigbee. In KiCad select the front GND zone named **SABLE TriLink | © by Sable and Pythagoras 2027**. All artwork is native polygon geometry, with no external font needed to refill or plot.

Etching removes copper in 51 contours. Bridges in enclosed glyphs preserve a single connected fill. Eighteen ground vias with 0.50 mm lands and 0.25 mm drills stitch the perimeter. The 1,582 track segments and 275 footprints are unchanged from step 23. No lettering is cut into the reference planes.

The preview shows the front copper contour and drill locations with enhanced contrast. The green solder mask covers the mark. An opaque mask could hide it. Confirm contrast and preservation of the bridges during [CAM review](CAM22.md). Existing assembly and fabrication holds remain open.

## Reproduce the artwork check

Run from the repository root with KiCad 10, its pcbnew Python bindings and Inkscape. These plots are for inspection only. Follow the [assembly workflow](../../assembly/README.md) for stencil filtering.

```sh
mkdir -p build/mark
kicad-cli pcb export gerbers --no-protel-ext -l F.Cu,F.Mask,F.Silkscreen,F.Paste,In1.Cu,In3.Cu -o build/mark project/SABLE-A03-09.kicad_pcb
/usr/bin/python3 tools/mark24.py build/mark > checks/Mark24.txt
inkscape build/mark/mark.svg -o docs/TriLink24.png
```

[Gerber comparison](../../checks/Mark24.txt) · [DRC and parity](../../checks/Parity24.txt) · [Return paths](../../checks/After24.txt) · [Assembly review](../../checks/Assembly24.txt)
