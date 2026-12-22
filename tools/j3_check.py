"""Compare J3 to an explicit powered expansion header contract in the schematic, PCB and BOM."""
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import pcbnew as pcb

if not __debug__:
    raise SystemExit('Run with assertions enabled')
root = ET.parse(sys.argv[1])
board = pcb.LoadBoard(str(next(Path("project").glob("*.kicad_pcb"))))
values = {c.get("ref"): c.findtext("value") for c in root.findall("./components/comp")}
with open("project/BOM.csv", encoding="utf-8-sig") as f:
    bom = {r["Ref"]: r for r in csv.DictReader(f)}
sch = {(n.get("ref"), n.get("pin")): net.get("name")
       for net in root.findall("./nets/net") for n in net.findall("node")}
pads = {(f.GetReference(), p.GetNumber()): p.GetNetname()
        for f in board.GetFootprints() for p in f.Pads() if p.GetNumber()}
outputs = {2: ("TX", 4, "R70"), 4: ("RTS_N", 6, "R72"), 6: ("DTR_N", 10, "R73")}
inputs = {3: ("RX", 1, "R71"), 5: ("CTS_N", 5, "R74"), 7: ("DSR_N", 9, "R75"),
          8: ("DCD_N", 8, "R76"), 9: ("RI_N", 7, "R79")}
for title, nets in (("Schematic", sch), ("PCB", pads)):
    def endpoints(net):
        return {key for key, name in nets.items() if name == net}
    assert {pin for ref,pin in nets if ref == "J3"} == set(map(str, range(1,11)))
    for i in range(1,11):
        header = ("J3", str(i))
        if i == 1:
            assert endpoints("3V3_AUX") == {header, ("U29","6"), ("C68","1")}
            for r, value in {"U29":"TPS2553DBVR-1", "R112":"210k", "C67":"100n", "C68":"100n"}.items():
                part = board.FindFootprintByReference(r)
                assert not part.IsDNP() and bom[r]["Assembly"] == "FIT"
                assert values[r] == part.GetValue() == bom[r]["Value"] == value
            assert endpoints(nets["U29","5"]) == {("U29","5"),("R112","1")}
            assert endpoints(nets["U29","4"]) == {("U29","4")}
            for key in (("U29","1"), ("U29","3"), ("C67","1")):
                assert nets[key] == "3V3_DIG"
            for ref in ("C67","C68","U29","R112"):
                assert nets[ref,"2"] == "GND"
            print(title, i, "3V3_AUX from U29.6, EN tied to 3V3_DIG, ILIM 210k")
            continue
        if i == 10:
            assert nets[header] == "GND"
            print(title, i, "GND")
            continue
        signal, pin, r = (outputs | inputs)[i]
        name = "/06 - CP2108/AUX_" + signal
        bridge = ("U14", str(pin))
        part = board.FindFootprintByReference(r)
        value = "33" if i in outputs else "47k"
        assert values[r] == part.GetValue() == bom[r]["Value"] == value, r
        assert not part.IsDNP() and bom[r]["Assembly"] == "FIT"
        if i in outputs:
            assert endpoints(name) == {header, (r, "2")}, name
            assert endpoints(name + "_SRC") == {bridge, (r, "1")}, name
            role = "series"
        else:
            assert endpoints(name) == {header, bridge, (r, "2")}, name
            assert nets[r, "1"] == "3V3_DIG"
            role = "pull-up to 3V3_DIG"
        print(title, i, signal, "U14." + str(pin), r, value, role)
print("PASS J3 has one ground, eight signals and one protected supply output")
