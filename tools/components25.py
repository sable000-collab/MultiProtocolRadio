"""Run from project root with Python 3 and KiCad 10. No network required."""
import csv
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions must be enabled")


def read(name):
    with open(name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def index(name, key):
    data = read(name)
    d = {r[key]: r for r in data}
    assert len(d) == len(data), name
    return d


bom = index("project/BOM.csv", "Ref")
parts = index("assembly/Candidates23.csv", "Candidate MPN")
review = index("assembly/Review25.csv", "MPN")
assert parts.keys() == review.keys() and len(parts) == 65
with tempfile.TemporaryDirectory() as tmp:
    xml = Path(tmp) / "board.xml"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                    "-o", str(xml), "project/SABLE-A03-09.kicad_sch"], check=True)
    root = ET.parse(xml)
comps = root.findall("./components/comp")
assert len(comps) == len(bom) == 267
assert {c.get("ref") for c in comps} == set(bom)
for c in comps:
    r = bom[c.get("ref")]
    assert c.findtext("value") == r["Value"] and c.findtext("footprint") == r["KiCad footprint"], r
nets = {n.get("name"): sorted(p.get("ref")+"."+p.get("pin") for p in n.findall("node"))
        for n in root.findall("./nets/net")}
assert nets == {k: sorted(v["Pins"].split()) for k,v in index("project/Connections.csv","Net").items()}
print("Schematic matches BOM values and footprints:", len(bom))
print("Connections match schematic:", len(nets), "nets,", sum(map(len,nets.values())), "pin entries")

fit = {}
ldo_caps = "C3225X7R1C226M250AC"
assert parts[ldo_caps]["References"].split() == ["C14", "C17", "C20", "C23"]
for mpn, item in parts.items():
    refs = item["References"].split()
    detail = review[mpn]
    assert refs == detail["References"].split() and len(refs) == int(detail["Count"])
    assert detail["Evidence URL"].startswith("https://") and detail["Component screen and remaining checks"]
    for ref in refs:
        assert ref not in fit
        fit[ref] = mpn
        row = bom[ref]
        val = row["Value"].split()[0]
        spec = row["Specification"]
        if mpn.startswith(("RC0", "RT0", "CC0", "CC1")):
            assert "_"+mpn[2:6]+"_" in row["KiCad footprint"], ref
        if mpn.startswith(("RC0","RT0")):
            def ohms(s):
                return float(s.upper().replace("K",".").replace("R",".")) * (1000 if "K" in s.upper() else 1)
            assert ohms(mpn.split("07",1)[1][:-1]) == ohms(val), ref
            if val != "0":
                assert spec.startswith("0.1%" if mpn[6]=="B" else "1%") and mpn[6] in "BF"
        if mpn == ldo_caps:
            assert item["Manufacturer"] == "TDK" and val == "22u" and spec.startswith("X7R 16V")
            assert "_1210_" in row["KiCad footprint"] and "ESL <2nH" in spec
        if mpn.startswith(("CC0","CC1")):
            pf = int(mpn[-3:-1])*10**int(mpn[-1])
            number, unit, frac = re.fullmatch(r"([0-9.]+)([nu])([0-9]*)",val).groups()
            assert pf == round(float(number+("."+frac if frac else ""))*{"n":1000,"u":1000000}[unit]), ref
            volts = {"6":10,"7":16,"8":25,"9":50}[mpn[-6]]
            need = int(re.search(r"(\d+) *V",row["Value"]+" "+spec)[1])
            assert volts >= need and (("NPO" in mpn and "C0G" in spec) or ("X7R" in mpn and "X7R" in spec)), ref
assert set(fit) == {r for r,v in bom.items() if v["Assembly"] == "FIT"}
smt = {}
for group in read("assembly/BOM23-review.csv"):
    refs = group["Designator"].split(",")
    assert group["Manufacturer"] == parts[group["Manufacturer Part Number"]]["Manufacturer"]
    assert len(refs) == int(group["Quantity"])
    for ref in refs:
        assert ref not in smt
        smt[ref] = group["Manufacturer Part Number"]
        assert bom[ref]["KiCad footprint"].split(":")[-1] == group["Footprint"]
tht = {r:v["Candidate MPN"] for r,v in index("assembly/THT23.csv","Designator").items()}
assert set(smt) == set(index("assembly/CPL23-review.csv","Designator"))
assert not smt.keys() & tht.keys() and {**smt,**tht} == fit
assert {r:v["Status"] for r,v in index("assembly/Excluded23.csv","Designator").items()} == {
    r:v["Assembly"] for r,v in bom.items() if r not in fit}
print(len(parts),"MPNs,",len(fit),"fitted,",len(smt),"SMT,",len(tht),"THT,",len(bom)-len(fit),"excluded")
print("Yageo nominal, case and rating checks:",sum(p.startswith(("RC0","RT0","CC0","CC1")) for p in parts),"MPNs")
print("Offline consistency only. Sources, leakage, curves, transient ratings and orderability need engineering review.")

# Inputs from TI TPS2660 section 7.5. Resistors in kOhm and pin currents in mA.
from itertools import product
for label, limits, uv in [
    ("UV rise",(1.175,1.225),True), ("UV fall",(1.080,1.125),True),
    ("OV rise",(1.170,1.225),False), ("OV fall",(1.085,1.125),False)]:
    v = []
    for a,b,c,i,j,t in product((.99,1.01),(.99,1.01),(.99,1.01),
                                (-.0001,.0001),(-.0001,.0001),limits):
        top,mid,low = 82*a,3.48*b,7.5*c
        imid = (t + j*low)/(mid+low) if uv else t/low+j
        v.append((t if uv else t+imid*mid)+top*(imid+i))
    print(f"{label} {min(v):.4f} to {max(v):.4f} V")
for s in (-1,1):
    d = 1+.001*s
    u2 = .8*(1+.01*s)*(1+4*d/(2-d))
    ldo = (100+2*s)*.033*d
    vbus = 5*47.5*(1+.01*s)/(47.5*(1+.01*s)+22.1*(1-.01*s))
    print(f"Corner {s:+d} U2 at 25 C {u2:.4f} V, SET {ldo:.4f} V, 5 V divider {vbus:.4f} V")
