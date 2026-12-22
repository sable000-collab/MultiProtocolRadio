"""A03 Step 26. Engineering bounds and linear filter response, SI units."""
import csv
from itertools import product
import numpy as np
from scipy.linalg import expm

if not __debug__:
    raise SystemExit("Assertions required")
with open("project/BOM.csv",encoding="utf-8-sig") as file:
    bom = {r["Ref"]:r["Value"].split()[0] for r in csv.DictReader(file)}
for ref, value in dict(C2="100n", C4="100u", C8="47n", L1="1uH", R4="12k",
                       R5="0R22", R8="40k0", R9="10k0", R112="210k").items():
    assert bom[ref] == value,ref
for i in range(4):
    assert bom[f"R{10+2*i}"]=="374R" and bom[f"R{11+2*i}"]=="33k"
    assert bom[f"C{13+3*i}"]=="470n"

print("A03 | estimates only | no measured values")
for name,cap,cur,gain in [("fast",90,5.5,25.5),("nominal",100,4.7,24.6),("slow",110,4,23.75)]:
    slope=cur*gain/cap  # V/ms
    print(f"U1 {name} at 12 V: {12/slope:.3f} ms, 120 uF C4 draws {120*slope:.1f} mA")
    if name=="nominal":
        assert abs(12/slope-10.38)<.01
print("U2 SS ms (C8 +/-10%, reference and charging current corners)",
      round(47*.9*.784/6.5,3),round(47*.8/5.5,3),round(47*1.1*.816/4.5,3))
print("Four nominal 300 mA loads, 12 V at 90%:",round(4*1.2/(12*.90),3),"A before overhead")
# Temperature envelope of U2 FB reference, independent sign allowance for leakage.
lo=.784*(1+4*.999/1.001)-.15e-6*40040
hi=.816*(1+4*1.001/.999)+.15e-6*40040
print(f"U2 modeled {lo:.4f}..{hi:.4f} V")
setlo,sethi=.098*32.967,.102*33.033
print(f"SET {setlo:.4f}..{sethi:.4f} V before offset")
# 25 mA per LDO ground allowance drawn from the 500 mA data point.
imax=4*.325+.005
for v in (12,10.6,9.0):
    print(f"At TP4 {v:.1f} V, 80% efficiency, {imax:.3f} A buck load: {imax*hi/(v*.8):.3f} A")
print("Thermal screen at high rail, low SET and 25 mA ground allowance")
print(f"One LDO {(hi-setlo)*.3+hi*.025:.3f} W, four {4*((hi-setlo)*.3+hi*.025):.3f} W")
print(f"Buck conversion loss at 80% {imax*hi*(1/.8-1):.3f} W")
paths={53.3:("U3",32.68),71.7:("U6",14.38),202.3:("U4",30.93),355.7:("U5",25.38)}
for x,(ref,length) in paths.items():
    shared=sum(min(abs(x-277),abs(y-277)) for y in paths if (x-277)*(y-277)>0)
    drop=.325*.01724*(1+.00393*50)*(shared/(5*.0152)+length/(1.85*.035))/1000
    spare=lo-drop-sethi-.350
    print(f"{ref} at 70 C copper: positive path {drop*1000:.1f} mV, remaining dropout margin {spare*1000:.1f} mV")
    assert spare>0
print("U6 available within 300 mA after J3 and 56 mA typical bridge:",
      [300-56-j for j in (0,100,150)],"mA at 0/100/150 mA")

# TP2 modeled as an imposed source through Rs. C3, then L1 with DCR, then C5..7
# in parallel with R5 + ESR + C4. State = (V3, IL1, Vbuck, V4).
def response(rs, c_in, l, c4, esr, ramp, step, dt=.1, c3=1.0):
    # c3 in uF, time in us and inductance in uH
    rd=.22+esr
    a=np.array([[-1/(rs*c3),-1/c3,0,0],[1/l,-.0062/l,-1/l,0],
                [0,1/c_in,-1/(rd*c_in),1/(rd*c_in)],[0,0,1/(rd*c4),-1/(rd*c4)]])
    b=np.array([[1/(rs*c3),0],[0,0],[0,-1/c_in],[0,0]])
    # Exact matrix exponential for a linear ramp or a step between sample times.
    init=np.zeros(6)
    if ramp:
        forcing=b[:,0]
        init[5]=1/ramp
    else:
        forcing=b[:,1]
        init[4]=step
    m=np.zeros((6,6))
    m[:4,:4]=a
    m[:4,4]=forcing
    m[4,5]=1
    transition=expm(m*dt)
    points=[]
    for i in range(round(400/dt)):
        points.append(init[:4])
        init=transition@init
    v3,il,vb,v4=np.array(points).T
    ir=(vb-v4)/rd
    if ramp:
        # Settled slope. Sample the first 400 us and superpose the end of ramp.
        end=c4/ramp-ir
        peak=max(abs(ir).max(),abs(end).max(),c4/ramp)
        return peak,.22*peak**2,abs(ir[-1]-c4/ramp)
    return -min(vb),max(abs(ir)),np.sum(ir**2)*dt*.22  # V, A, microjoules

grid=list(product((.10,.25), (6.,20.),(.8,1.2),(80.,120.),(.015,.06)))
print("Linear filter cases",len(grid),"Rs ohm, C5..7 uF, L1 uH, C4 uF, ESR ohm")
for name,ramp,step in [("fast ramp",90e3/(5.5*25.5),0),("load step",0,.60)]:
    data=np.array([response(*case,ramp,step) for case in grid])
    assert np.isfinite(data).all()
    if ramp:
        assert data[:,2].max()<.001
        print("R5 max ramp current A, power W:",data.max(axis=0)[:2].round(5))
    else:
        i=data[:,0].argmax()
        print("Worst TP4 dip case",grid[i])
        print("Independent maxima: TP4 dip V, R5 current A, R5 energy uJ over 400 us:",data.max(axis=0).round(5))
    finer=np.array([response(*case,ramp,step,dt=.05) for case in grid])
    assert np.allclose(data[:,:2],finer[:,:2],rtol=.005)
print("Peak convergence within 0.5% at half sample interval")
