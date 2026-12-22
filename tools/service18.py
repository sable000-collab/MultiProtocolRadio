"""Check UART3 placement and service access from the component side in KiCad 10."""
import csv
from pathlib import Path
import pcbnew as p

board = p.LoadBoard(str(next(Path('project').glob('*.kicad_pcb'))))
fp = board.FindFootprintByReference
with open('project/Placement21.csv') as f:
    rows = list(csv.DictReader(f))
for row in rows:
    part = fp(row['Ref'])
    origin = part.GetPosition()
    assert abs(origin.x/1e6-24-float(row['X_mm'])) < 0.001, row
    assert abs(174-origin.y/1e6-float(row['Y_up_mm'])) < 0.001, row
    assert abs((part.GetOrientationDegrees()-float(row['deg'])+180)%360-180) < 0.01, row
print('Placement and orientation checked',len(rows))
for i in range(10):
    pad = fp('J3').FindPadByNumber(str(i+1))
    q = pad.GetPosition()
    assert abs(q.x/1e6-24-(58.78-2.54*(i//2))) < .001
    assert abs(174-q.y/1e6-(6.55-2.54*(i%2))) < .001
    if i == 0:
        assert pad.GetNetname() == "3V3_AUX"
    if i == 9:
        assert pad.GetNetname() == 'GND'
print('J3 pin 1 at upper right, pin 1 switched power and pin 10 ground')
for ref in ('D13','D14'):
    led = fp(ref)
    assert led.IsDNP()
    net = led.FindPadByNumber('1').GetNetname()
    tracks = [a for a in board.GetTracks() if a.GetNetname() == net]
    vias = sum(isinstance(a,p.PCB_VIA) for a in tracks)
    length = sum(a.GetLength() for a in tracks if not isinstance(a,p.PCB_VIA))/1e6
    print(f'{ref} {net} {length:.2f} mm, {vias} vias')
# Conservative 22 x 10 mm insertion rectangle centered on the header.
for f in board.GetFootprints():
    if f.GetReference() == 'J3':
        continue
    box = f.GetBoundingBox(False,False)
    if box.GetRight()/1e6-24 > 42.7 and box.GetLeft()/1e6-24 < 64.7:
        if 174-box.GetTop()/1e6 > .28 and 174-box.GetBottom()/1e6 < 10.28:
            raise AssertionError(f.GetReference())
print('PASS 22 x 10 mm J3 insertion rectangle free of adjacent footprint bodies')
