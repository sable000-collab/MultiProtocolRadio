"""Check A03 supply boundaries and the selected 2.5 mm input."""
import csv
from itertools import product
import pcbnew as p

if not __debug__:
    raise SystemExit("Assertions required")
board = p.LoadBoard("project/SABLE-A03-09.kicad_pcb")
nets = {}
for f in board.GetFootprints():
    for pad in f.Pads():
        if pad.GetNumber():
            nets.setdefault(pad.GetNetname(), set()).add(f.GetReference()+"."+pad.GetNumber())


def exact(net, pins):
    assert nets[net] == set(pins.split()), (net, nets[net])


def contains(net, pins):
    assert set(pins.split()) <= nets[net], net


usb = "/05 - USB-C/"
exact(usb+"VBUS_RAW","J2.A4 J2.A9 J2.B4 J2.B9 D5.1 R39.1")
exact(usb+"VBUS_DIV","R39.2 R40.1 U12.2")
exact("VBUS_DET","U12.4 R41.1 TP26.1 U13.1 U14.61 U27.1")
exact(usb+"CC1","J2.A5 D4.1 R37.1")
exact(usb+"CC2","J2.B5 D4.2 R38.1")
exact(usb+"PORT_DP","J2.A6 J2.B6 D3.1 U13.4")
exact(usb+"PORT_DM","J2.A7 J2.B7 D3.2 U13.6")
exact("USB_DP","U13.3 U14.62")
exact("USB_DM","U13.7 U14.63")
exact("USB_AWAKE","U14.19 R104.1 U27.2")
for singleton in ("U13.2","U13.8","D5.2","J1.3"):
    assert any(pins == {singleton} and net.startswith("unconnected-") for net,pins in nets.items())
contains("3V3_DIG","U12.5 U13.10 U14.3 U14.24 U14.39 U14.58 U14.60")
contains("GND","J1.2 J2.SH J2.A1 J2.A12 J2.B1 J2.B12 D3.3 D4.3 D5.3 R37.2 R38.2 R40.2 R41.2 U12.3 U13.5 U13.9")
exact("Net-(F1-Pad1)","F1.1 J1.1")
for ref,val in dict(R37="5k10",R38="5k10",R39="22k1",R40="47k5",R41="10k",
                    U12="SN74LVC1G17DBVR",U13="TS3USB30EDGSR",D5="TPD2E2U06DCKR").items():
    assert board.FindFootprintByReference(ref).GetValue()==val,ref
print("PASS J2 VBUS sense only, CC, data, unused channels, supply and guard tap")
jack = board.FindFootprintByReference("J1")
assert jack.GetValue()=="PJ-102BH"
for pin,offset in {"1":(0,0),"2":(6,0),"3":(3,4.7)}.items():
    a=jack.FindPadByNumber(pin)
    d=a.GetPosition()-jack.GetPosition()
    drill=a.GetDrillSize()
    assert drill.x==drill.y==1600000
    assert (d.x/1e6,-d.y/1e6)==offset
print("PASS J1 in board axes, 3 x 1.60 mm, pin 2 (+6,0), pin 3 (+3,+4.7) mm")
print("VBUS divider, +/-1% resistors, +/-5 uA U12 input sensitivity")
for v in (0,4.4,4.75,5,5.25,5.5):
    points=[]
    for h,l,i in product((.99,1.01),(.99,1.01),(-5e-6,5e-6)):
        r,s=22100*h,47500*l
        points.append((v-i*r)*s/(r+s))
    print(f"Driven {v:.2f} V -> {min(points):.3f}..{max(points):.3f} V")
    if v>=4.4:
        assert min(points)>2.74 and max(points)<5.5
print(f"Unplugged, 5 uA through R40 only: {5e-6*47500*1.01:.3f} V max from U12 alone")
print(f"5 V nominal divider {5e6/69600:.2f} uA excluding CC and leakage")
print("10 nF option, nominal time constants in us: driven %.1f, open %.1f" %
      (1e-2*22100*47500/69600,1e-2*47500))
print("U13 absolute D limit for positive local VCC = VCC + 0.3 V")
for v in (3.3,3.06,2.7,2.0,1.0):
    print(f"VCC {v:.2f} V -> {v+.30:.2f} V absolute, headroom vs example 3.3 V host high {v-3:.2f} V")
print("No transient, analog isolation or physical fit certification")
with open("assembly/THT23.csv") as file:
    row, = [r for r in csv.DictReader(file) if r["Designator"]=="J1"]
assert row["Candidate MPN"]==jack.GetValue() and row["Footprint"]==jack.GetFPIDAsString()
print("PASS J1 PJ-102BH in assembly list and native PCB")
