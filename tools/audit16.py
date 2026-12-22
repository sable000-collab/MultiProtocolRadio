"""Geometry screens for the filled six-layer board. Run with KiCad 10 system Python."""
import collections
import glob
import math

import pcbnew as p

if not __debug__:
    raise SystemExit("Assertions required")

b = p.LoadBoard(glob.glob('project/*pcb')[0])

def q(a):
    """Project coordinates in mm, relative to the board lower left."""
    return (round(a.x / 1000000.0 - 24, 4), round(174 - a.y / 1000000.0, 4))

def pt(x, y):
    return p.VECTOR2I(round((x + 24) * 1000000.0), round((174 - y) * 1000000.0))

def via(t):
    return isinstance(t, p.PCB_VIA)
L = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.In3_Cu, p.In4_Cu, p.B_Cu]
V = [t for t in b.GetTracks() if via(t)]
TR = [t for t in b.GetTracks() if not via(t)]
G = [q(t.GetPosition()) for t in V if t.GetNetname() == 'GND']
G += [q(t.GetPosition()) for f in b.GetFootprints() for t in f.Pads() if t.GetNetname() == 'GND' and t.GetAttribute() == p.PAD_ATTRIB_PTH]

def dist(a):
    return min((math.dist(a, g) for g in G))

def signal(n):
    return n not in ('GND', 'P4V0', '/EF_RTN') and (not n.startswith('3V3_'))

def uart(n):
    return n.startswith(('ZB_', 'ZW_', 'THR_')) and n.split('_', 1)[1] in ('TX', 'RTS_N', 'RX', 'CTS_N')
for label, fn in [('signal', signal), ('radio UART trunk', uart)]:
    vv = sorted(((dist(q(t.GetPosition())), t.GetNetname(), q(t.GetPosition())) for t in V if fn(t.GetNetname())))
    print(label, len(vv), 'vias, nearest GND via or PTH > 3 mm:', sum((d > 3 for d, n, a in vv)), 'max %.2f mm' % vv[-1][0], vv[-1][1:])
print('GND vias', sum((a.GetNetname() == 'GND' for a in V)))

# Midpoint samples along the trace center, with at most 0.1 mm per sample.
# Plane voids include normal via clearances. The model does not infer current.
for layer in [0, 2, 5]:
    ref = {0: 1, 2: 3, 5: 4}[layer]
    zones = [(z.GetNetname(), z.GetFilledPolysList(L[ref])) for z in b.Zones() if z.GetLayer() == L[ref]]
    stats = collections.Counter()
    for t in TR:
        if t.GetLayer() != L[layer] or not uart(t.GetNetname()):
            continue
        x, y = q(t.GetStart())
        X, Y = q(t.GetEnd())
        length = t.GetLength() / 1000000.0
        count = max(1, math.ceil(length / 0.1))
        for i in range(count):
            r = (i + 0.5) / count
            P = pt(x + (X - x) * r, y + (Y - y) * r)
            name = next((n for n, f in zones if f.Contains(P)), 'void')
            stats[name] += length / count
    print('L%d radio UART projected onto L%d (mm)' % (layer + 1, ref + 1), {n: round(v, 2) for n, v in sorted(stats.items())})

# Compare individual straight L3 spans. No merging across bends or branches.
h = []
for t in TR:
    if t.GetLayer() != L[2]:
        continue
    x, y = q(t.GetStart())
    X, Y = q(t.GetEnd())
    if y == Y and abs(x - X) > 10:
        h.append((t.GetNetname(), min(x, X), max(x, X), y, t.GetWidth() / 2000000.0))
for i, (n, x, X, y, w) in enumerate(h):
    for m, a, A, c, u in h[i + 1:]:
        d = min(X, A) - max(x, a)
        if n == m or d < 30 or (not (uart(n) or uart(m))):
            continue
        gap = abs(y - c) - w - u
        if gap < 0.46:
            print('L3 parallel', n, m, 'overlap %.1f mm, gap %.3f mm' % (d, gap))
f = b.FindFootprintByReference('U14')
pads = [f.FindPadByNumber(str(k)) for k in range(1, 65)]

def web(a, c):
    """U14 rounded lands with radial mask expansion."""
    gap = []
    radius = sum(i.GetRoundRectCornerRadius() for i in (a,c))
    for attr in ('x', 'y'):
        pitch = abs(getattr(a.GetPosition(), attr) - getattr(c.GetPosition(), attr))
        size = sum((i.GetBoundingBox().GetWidth() if attr == 'x' else i.GetBoundingBox().GetHeight() for i in (a, c))) / 2
        gap.append(max(0, pitch - size + radius))
    return (math.hypot(*gap) - radius - sum((i.GetSolderMaskExpansion(p.F_Mask) for i in (a, c)))) / 1000000.0
print('U14 nominal mask web, row %.4f mm, corner %.4f mm' % (web(pads[0], pads[1]), web(pads[15], pads[16])))
print('Radio trunk trace lengths by layer, mm (sum includes branches)')
for net in sorted({t.GetNetname() for t in TR if uart(t.GetNetname())}):
    lengths = [sum((t.GetLength() for t in TR if t.GetLayer() == l and t.GetNetname() == net)) / 1000000.0 for l in [L[0], L[2], L[5]]]
    print(f'{net:10} L1 {lengths[0]:6.2f} L3 {lengths[1]:6.2f} L6 {lengths[2]:6.2f} vias {sum((t.GetNetname() == net for t in V))}')
for t in V:
    if uart(t.GetNetname()) and dist(q(t.GetPosition())) > 3:
        print(t.GetNetname(), q(t.GetPosition()), 'nearest GND %.2f mm' % dist(q(t.GetPosition())))
for ref in ('U3', 'U4', 'U5', 'U6'):
    f = b.FindFootprintByReference(ref)
    pad = f.FindPadByNumber('13')
    assert pad.GetNetname() == 'GND' and (pad.GetSize().x, pad.GetSize().y) == (1651000, 2845000)
    assert len([a for a in f.Pads() if a.GetNumber()]) == 13
print('PASS U3-U6: 12 leads plus exposed GND pad 13, nominal 1.651 x 2.845 mm')
