"""Verify the actual filled L2/L4 ground around each radio UART return via."""
from pathlib import Path
import math
import pcbnew as pcb

board = pcb.LoadBoard(str(next(Path('project').glob('*.kicad_pcb'))))
planes = (pcb.In1_Cu, pcb.In3_Cu)
zones = [z for z in board.Zones() if z.GetNetname() == "GND" and z.GetLayer() in planes]
fills = [[z.GetFilledPolysList(layer) for z in zones if z.GetLayer() == layer]
         for layer in planes]

def xy(via):
    p = via.GetPosition()
    return round(p.x / 1e6 - 24, 4), round(174 - p.y / 1e6, 4)

def bonded(v):
    # Probe halfway across the annular ring, outside the drilled hole.
    r = (v.GetDrillValue() + v.GetWidth(pcb.F_Cu)) / 4
    for i in range(16):
        theta = math.tau * i / 16
        q = v.GetPosition() + pcb.VECTOR2I(round(r*math.cos(theta)), round(r*math.sin(theta)))
        if not all(any(poly.Contains(q) for poly in plane) for plane in fills):
            return False
    return True

nets = {prefix + '_' + suffix for prefix in ('ZB', 'THR', 'ZW')
        for suffix in ('RX', 'TX', 'CTS_N', 'RTS_N')}
vias = [t for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)]
radio = [v for v in vias if v.GetNetname() in nets]
ground = [v for v in vias if v.GetNetname() == 'GND'
          and all(v.IsOnLayer(layer) for layer in planes) and bonded(v)]
points = [xy(v) for v in ground]
print('GND vias with 16/16 annular samples on both L2 and L4:', len(points))
print('Project coordinates in mm from lower left. Grounded component pads excluded.')
rows = []
for v in radio:
    a = xy(v)
    distance, g = min((math.dist(a, p), p) for p in points)
    rows.append((distance, v.GetNetname(), a, g))
for d, n, a, g in sorted(rows, reverse=True):
    print(f'{n:10} {str(a):19} GND {str(g):19} {d:.3f} mm')
print('Radio UART vias:',len(rows),'over 3 mm:',sum(d>3 for d,*_ in rows))
if len(rows) != 43 or any(d > 3 for d,*_ in rows):
    raise SystemExit('Review radio return placement')
