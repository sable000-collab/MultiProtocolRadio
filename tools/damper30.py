"""R5 screening, run at repo root after power29.py. SI except us, uF, uJ."""
import csv
from math import sqrt, exp

if not __debug__:
    raise SystemExit("Assertions required")
with open("project/BOM.csv",encoding="utf-8-sig") as src:
    bom = {r["Ref"]: r["Value"].split()[0] for r in csv.DictReader(src)}
assert (bom["C4"],bom["R5"],bom["C2"])==("100u","0R22","100n")
with open("assembly/Candidates23.csv") as src:
    assert [r["Candidate MPN"] for r in csv.DictReader(src) if r["References"]=="R5"]==["ERJ-8RQFR22V"]

r=.22
rated=.25
print("R5 25 C nominal screen | no pulse limit inferred")
print("Rated V and A, 2.5x voltage test V and equivalent W",
      *(round(v,4) for v in (sqrt(r*rated),sqrt(rated/r),2.5*sqrt(r*rated),6.25*rated)))
# Linear TP4 ramp. Exact RC solution including decay after the ramp ends.
for label,c,slope in [("nominal",100,4.7*24.6/100),("fast",120,5.5*25.5/90)]:
    tau=c*(r+.027)
    duration=12000/slope
    current=c*slope/1000
    power=current**2*r
    energy=power*(duration-tau*(1-exp(-duration/tau)))
    print(label,"ramp upper mA, mW, integrated uJ",round(current*1000,2),
          round(power*1000,2),round(energy,2))
    assert power<rated
# Existing model outputs. Fail closed if scenario names or assumptions change.
with open("checks/Power29.txt") as f:
    cases={a[0]:float(a[4]) for a in map(str.split,f) if len(a)==5 and a[1]=="0"}
assert set(cases)=={"stress","moderate","plan"}
for label,v,c,esr in [("moderate",12,100,.027),("plan",12,100,.027),("stress",11.2,80,.060)]:
    # Model-only bound. Positive branch current cannot exceed P/Vmin during discharge.
    watts={"moderate":4*.6/.9,"plan":4*1.2/.9,"stress":4.0925*1.305/.8}[label]
    peak=watts/8
    print(label,"discharge mW bound, uJ",round(1000*r*peak**2,2),cases[label])
    assert r*peak**2<rated
    # Counterfactual instantaneous TP4 clamp, C4 initially at 8 V.
    # The R5 energy is a fraction of total loss, not total capacitor energy.
    dv=v-8
    print("  ideal clamp recovery dV, peak W, tau us, R5 uJ",
          round(dv,2),round(r*(dv/(r+esr))**2,2),round(c*(r+esr),2),
          round(.5*c*dv**2*r/(r+esr),2))
print("Ideal 12 V clamp from zero: C4=120 uF, ESR=15 mOhm, R5 mJ",
      round(.5*120*12**2*r/(r+.015)/1000,3))
