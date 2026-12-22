"""Verify numbered pad nets and export review geometry in Placement21 coordinates."""
import csv
from pathlib import Path
import pcbnew as pcb

if not __debug__:
    raise SystemExit("Assertions required")
out = Path("build/review34")
out.mkdir(exist_ok=True, parents=True)
board = pcb.LoadBoard("project/SABLE-A03-09.kicad_pcb")
expected = {}
with open("project/Connections.csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        for key in row["Pins"].split():
            assert key not in expected, key
            expected[key] = row["Net"]

def xy(p):
    return (round(p.x/1e6-24, 6), round(174-p.y/1e6, 6))

def save(name, fields, rows):
    with (out / (name+".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields.split())
        w.writerows(sorted(rows))
    print(name, len(rows))

seen = set()
pads = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        key = fp.GetReference()+"."+pad.GetNumber()
        net = pad.GetNetname()
        if pad.GetNumber():
            assert expected[key] == net, (key, net, expected[key])
            seen.add(key)
        else:
            assert not net, key
        pads.append((key, net, *xy(pad.GetPosition()), pad.GetSize().x/1e6,
                     pad.GetSize().y/1e6, pad.GetOrientationDegrees(),
                     pad.GetDrillSize().x/1e6, pad.GetDrillSize().y/1e6))
assert seen == expected.keys(), expected.keys()-seen
print("All numbered PCB endpoints match Connections.csv:", len(seen))
save("Pads", "Ref.Pin Net X Y LocalWidth LocalHeight Deg DrillX DrillY", pads)
tracks, vias = [], []
for item in board.GetTracks():
    if isinstance(item, pcb.PCB_VIA):
        vias.append((item.GetNetname(), *xy(item.GetPosition()), item.GetWidth(item.TopLayer())/1e6,
                     item.GetDrillValue()/1e6, board.GetLayerName(item.TopLayer()),
                     board.GetLayerName(item.BottomLayer())))
    else:
        assert type(item) is pcb.PCB_TRACK
        tracks.append((item.GetNetname(), item.GetLayerName(), *xy(item.GetStart()),
                       *xy(item.GetEnd()), item.GetWidth()/1e6))
save("Segments", "Net Layer X1 Y1 X2 Y2 Width", tracks)
save("Vias", "Net X Y Diameter Drill Start End", vias)

def pins(ref, names, sheet):
    for i, name in enumerate(names.split(), 1):
        key = f"{ref}.{i}"
        net = expected[key]
        if name == "-":
            assert net.startswith("unconnected-"), key
        else:
            if name in ("PORT_DP", "PORT_DM", "TO_RX", "TO_CTS_N", "M_RTS_N", "FROM_TX", "M_CTS_N", "RADIO_RX"):
                name = f"/{sheet}/{name}"
            assert net == name, (key, net, name)

assert expected["U1.6"] == expected["U1.8"] == expected["U1.17"] == "/EF_RTN"
assert expected["U1.9"] == "GND"
pins("U13", "VBUS_DET - USB_DP PORT_DP GND PORT_DM USB_DM - GND 3V3_DIG", "05 - USB-C")
for u, radio, sheet in [(16,"ZB","07 - Zigbee"), (20,"THR","08 - Thread"), (24,"ZW","09 - ZWave")]:
    pins(f"U{u}", f"3V3_DIG {radio}_TX {radio}_RTS_N TO_RX TO_CTS_N - GND "
         f"3V3_DIG - M_RTS_N FROM_TX M_CTS_N RADIO_RX 3V3_{radio}", sheet)
print("U1 MODE reference, U13 DGS port selection and U16/U20/U24 PW assignments match")
