"""Run from repository root. Inputs are manual curve readings, not guaranteed limits."""
import csv
from itertools import product
from math import pi
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO

if not __debug__:
    raise SystemExit("Run with assertions enabled")
with redirect_stdout(StringIO()):
    from power26 import response  # also runs the original regression

def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

parts = {}
for row in read("assembly/Candidates23.csv"):
    for ref in row["References"].split():
        assert ref not in parts
        parts[ref] = row["Candidate MPN"]
caps = {r["Ref"] for r in read("project/BOM.csv")
        if r["Assembly"] == "FIT" and r["Ref"].startswith("C")} - {"C4"}
pins = {p: r["Net"] for r in read("project/Connections.csv") for p in r["Pins"].split()}
tdk = "C3225X7R1C226M250AC"
rows, seen, estimates = [], set(), {}

def group(mpn, refs, role, uf, points, net=None):
    for n in refs:
        ref = f"C{n}"
        assert ref not in seen and parts[ref] == mpn, ref
        seen.add(ref)
        if net:
            assert pins[ref+".1"] == net and pins[ref+".2"] == "GND", ref
        src = ("https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/charasheet/c3225x7r1c226m250ac.pdf"
               if mpn == tdk else "https://yageogroup.com/download/specsheet/"+mpn)
        tol = 20 if mpn == tdk else 5 if "NPO" in mpn else 10
        for v, delta in points:
            vals = [""]*3
            if delta is not None:
                typ = uf*(1+delta/100)
                low = typ*(1-tol/100)
                stress = uf*(1+(delta-3)/100)*(1-tol/100)*.85
                estimates[n,v] = (typ,low,stress)
                vals = [round(x,6) for x in estimates[n,v]]
            rows.append([ref,mpn,role,pins[ref+".1"],pins[ref+".2"],uf,tol,v,
                         delta,*vals,src if delta is not None else ""])

group("CC1210KKX7R9BB225",[1],"Input",2.2,[(12,-5),(15.5,-9)],"/VIN_FUSED")
group("CC0805KRX7R7BB104",[2],"Ramp example vs EF_RTN",.1,[(.49,0)])
group("CC1206KKX7R9BB105",[3],"Filter source",1,[(12,-9),(15.5,-14)],"P12_PROT")
group("CC1210KKX7R9BB106",[5,6],"Buck input",10,[(12,-45),(15.5,-55)],"/02 - Filter + buck/VIN_BUCK")
group("CC0603KRX7R9BB104",[7],"HF bypass",.1,[(12,-3),(15.5,-8)],"/02 - Filter + buck/VIN_BUCK")
group("CC0805KRX7R7BB473",[8],"SS curve pending",.047,[(.8,None)])
small = "CC0603KRX7R7BB104"
group(small,[9],"BST to SW differential pending",.1,[(None,None)])
bulk = "CC1210KKX7R7BB226"
group(bulk,[10,11],"Buck local",22,[(4,-10)],"P4V0")
group("CC1206KKX7R7BB106",[12,15,18,21],"LDO input",10,[(4,-13)],"P4V0")
group("CC0805KKX7R7BB474",[13,16,19,22],"SET endpoint",.47,[(3.3,0)])
group(tdk,[14,17,20,23],"LDO output",22,[(3.3,-3)])
group("CC0603JRNPO9BN102",range(24,28),"C0G sense filter excluded",.001,[(None,None)])
group(small,[28],"Supervisor",.1,[(4,4)],"P4V0")
group("CC0603KRX7R6BB225",[35],"Bridge bypass",2.2,[(3.3,-17)],"3V3_DIG")
group("CC0603KRX7R8BB105",[37,39,41],"Bridge IO",1,[(3.3,-4)],"3V3_DIG")
group(bulk,[45,51,57,59],"Module bulk",22,[(3.3,-5)])
others = sorted(int(r[1:]) for r in caps-seen)
assert all(pins[f"C{i}.1"].startswith("3V3_") and pins[f"C{i}.2"]=="GND" for i in others)
group(small,others,"Local bypass",.1,[(3.3,4)])
assert seen == caps and len(caps)==65
assert {p for p,net in pins.items() if net=="P4V0" and p.startswith("C")} == {
    f"C{i}.1" for i in (10,11,12,15,18,21,28)}
for i,v,minimum in [(1,12,1),(35,3.3,1)]+[(i,4,4.7) for i in (12,15,18,21)]+[
        (i,3.3,10) for i in (14,17,20,23,57,59)]:
    assert estimates[i,v][2] >= minimum, i

print("A03 Step 28 | estimates, not measurements | uF typical / low initial / sensitivity")
print(len(seen),"fitted ceramics,",len({i for i,v in estimates}),"with curve estimates")
for label,ns,v in [("C35",[35],3.3),("C14",[14],3.3),("C5-C7",[5,6,7],12),
                   ("C5-C7",[5,6,7],15.5),("C10+C11",[10,11],4),
                   ("P4V0",[10,11,12,15,18,21,28],4)]:
    total = [sum(x) for x in zip(*(estimates[i,v] for i in ns))]
    print(label,v,"V",*(round(x,4) for x in total))
    if label=="C10+C11":
        assert total[0]>35 and total[2]>=25
        print("Above local 25-35 uF design target. Review U2 loop and load steps.")
for name,z in [("Yageo",1.7),("TDK",.7)]:
    print(name,"100 MHz apparent nH",round(z/(2*pi*.1),2))

# Broaden the Step 26 grid, retaining both original endpoints.
cases = list(product((.10,.25),(6.,20.),(.8,1.2),(80.,120.),(.015,.06),(.60,1.,1.30)))
for ramp,step in [(90e3/(5.5*25.5),0),(0,.60)]:
    def sample(case,dt):
        return response(*case[:-1],ramp,step,dt=dt,c3=case[-1])
    data = [sample(case,.1) for case in cases]
    fine = [sample(case,.05) for case in cases]
    for a,b in zip(data,fine):
        assert all(abs(x-y)<=.005*abs(y) for x,y in zip(a[:2],b[:2]))
    print(len(data),"cases, independent maxima",
          "R5 A / W / slope error A" if ramp else "TP4 dip V / R5 A / R5 uJ",
          *(round(max(x),6) for x in zip(*fine)))
with Path("assembly/Bias28.csv").open("w",newline="") as f:
    out = csv.writer(f,lineterminator="\n")
    out.writerow("Ref,MPN,Role,Pin1,Pin2,Nominal_uF,Tol_pct,Bias_V,Delta_pct,Typical_uF,LowInitial_uF,Sensitivity_uF,Curve".split(","))
    out.writerows(sorted(rows,key=lambda r:int(r[0][1:])))
