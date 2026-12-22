"""Inspect the TriLink mark in the saved KiCad board and its X2 front copper plot."""
import re
import sys
from pathlib import Path

import pcbnew as p

if not __debug__:
    raise SystemExit("Run with assertions enabled")
board = p.LoadBoard(str(next(Path("project").glob("*.kicad_pcb"))))
title = "SABLE TriLink | © by Sable and Pythagoras 2027"
zone, = [z for z in board.Zones() if z.GetZoneName()==title]
assert zone.GetLayer()==p.F_Cu and zone.GetNetname()=="GND"
assert zone.Outline().HoleCount(0)==51
filled = zone.GetFilledPolysList(p.F_Cu)
assert filled.OutlineCount()==1
points = filled.COutline(0)
vertices = [(points.CPoint(i).x,-points.CPoint(i).y) for i in range(points.PointCount())]
print(title)
print("F.Cu GND, 51 etched contours, one contiguous fill")
def inside(x,y):
    return 238 <= x/1e6 <= 332 and 111 <= abs(y)/1e6 <= 129
holes = []
for t in board.GetTracks():
    if not isinstance(t,p.PCB_VIA):
        continue
    v = t.GetPosition()
    if inside(v.x,v.y):
        assert t.GetNetname()=="GND" and filled.Contains(v)
        assert t.GetDrillValue()==250000
        holes.append((v.x,-v.y))
assert len(holes)==18
print("18 ground vias within plate")
folder = Path(sys.argv[1])
def plot(name):
    data = next(folder.glob('*-'+name+'.gbr')).read_text()
    assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data
    return data
regions = []
for region in re.findall(r'G36\*(.*?)G37\*',plot('F_Cu'),re.S):
    coords = [(int(x),int(y)) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*',region)]
    if len(coords)>1000 and all(inside(*v) for v in coords):
        regions.append(coords)
outline, = regions
assert outline[0]==outline[-1] and set(outline)==set(vertices)
print("Gerber F.Cu contour matches saved fill vertices:",len(outline)-1)
for layer in ("F_Mask","F_Paste","F_Silkscreen"):
    assert not any(inside(int(x),int(y)) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[123]\*',plot(layer)))
    print(layer, "no plot coordinates inside mark")
def xy(x,y):
    return (x/1e6-236,-y/1e6-109)
with (folder/'mark.svg').open('w') as f:
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 98 22" width="1960" height="440">',file=f)
    print('<rect width="98" height="22" fill="#103b36"/>',file=f)
    path = 'M'+' '.join('%.6f,%.6f'%xy(x,y) for x,y in outline)+'Z'
    print(f'<path fill="#85cca5" fill-rule="evenodd" d="{path}"/>',file=f)
    for x,y in holes:
        cx,cy = xy(x,y)
        print(f'<circle cx="{cx}" cy="{cy}" r=".125" fill="#285b49"/>',file=f)
    print('</svg>',file=f)
