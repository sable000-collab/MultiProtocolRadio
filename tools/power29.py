"""Step 29. Run from root with Python, SciPy and NumPy. See docs/design/Step29.md."""
import csv
from itertools import product
import numpy as np
from scipy.integrate import solve_ivp

if not __debug__:
    raise SystemExit("Assertions required")

def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

bom = {r["Ref"]:r["Value"].split()[0] for r in read("project/BOM.csv")}
for ref,value in dict(U1="TPS26600PWPR", U2="TPS62933FDRLR", C2="100n", C4="100u",
                      R5="0R22", R6="110k", R7="20k", R8="40k0", R9="10k0",
                      L2="3.3uH").items():
    assert bom[ref] == value, ref
nets = {r["Net"]:set(r["Pins"].split()) for r in read("project/Connections.csv")}
assert {"C4.2","U2.1","U2.4","R7.2"} <= nets["GND"]
assert nets["Net-(C4-Pad1)"] == {"C4.1","R5.2"}
assert {"R5.1","C5.1","C6.1","C7.1","TP4.1","U2.3","R6.1"} <= nets["/02 - Filter + buck/VIN_BUCK"]
assert nets["Net-(U2-EN)"] == {"R6.2","R7.1","U2.2"}
assert nets["/02 - Filter + buck/FB_4V"] == {"R8.2","R9.1","U2.8"}
refs = ["C10","C11","C12","C15","C18","C21","C28"]
assert {r+".1" for r in refs} == {p for p in nets["P4V0"] if p.startswith("C")}
bias = {r["Ref"]:r for r in read("assembly/Bias28.csv") if r["Bias_V"]=="4"}
assert set(bias)==set(refs)
typ = np.array([float(bias[r]["Typical_uF"]) for r in refs])
low = np.array([float(bias[r]["Sensitivity_uF"]) for r in refs])
assert np.isclose(typ.sum(),74.504)

# Time in microseconds, capacitance in uF. Start at the instant source isolation completes.
def hold(v0, watts, bulk, ceramic, series, extra=0, stop=8.0):
    # Optional ideal parallel capacitance models an optimistic alternative at TP4.
    fast = ceramic+extra
    def rhs(t,y):
        v,b,_ = y
        i = (b-v)/series
        return [(i-watts/v)/fast,-i/bulk,.22*i*i]
    def end(t,y):
        return y[0]-stop
    end.terminal = True
    end.direction = -1
    sol = solve_ivp(rhs,(0,20000),[v0,v0,0.],events=end,rtol=1e-8,atol=1e-10,
                    method="Radau")
    assert sol.success and len(sol.t_events[0])==1
    v,b,heat = sol.y[:,-1]
    duration = sol.t[-1]
    released = .5*(bulk*(v0*v0-b*b)+fast*(v0*v0-v*v))
    assert abs(released-watts*duration-heat*series/.22)<1e-4*released
    ideal = .5*(bulk+fast)*(v0**2-stop**2)/watts
    assert duration <= ideal
    return duration,ideal,heat

print("TP4 to 8 V after isolation | calculated only")
print("case / extra effective uF / us / ideal us / R5 uJ")
stress = 4.0925*1.305/.8
for name,args in [("moderate",(12.,4*.6/.9,100,11.1,.247)),
                  ("plan",(12.,4*1.2/.9,100,11.1,.247)),
                  ("stress",(11.2,stress,80,6,.28))]:
    for extra in (0,47,100):
        print(name,extra,*np.round(hold(*args,extra),2))
print("Fast-ramp added mA at +47/+100 uF",np.round(np.array([47,100])*5.5*25.5/90,2))
print("Stress ideal total uF to 8 V for 1.7 ms",round(2*stress*1700/(11.2**2-8**2),1))

# TI SLUAAG4 eqs 1-5. Replace the normalized load pole/zero with Zport/Rload.
def port(s,c,n_per_mm):
    def cap(i):
        return .005+2e-9*s+1/(s*c[i]*1e-6)
    def parallel(a,b):
        return a*b/(a+b)
    def wire(mm,branch=False):
        area = 1.85*.035 if branch else 5*.0152
        return mm*(.01724*1.1965/(1000*area)+s*n_per_mm*1e-9)
    # Shared trunk from x=277. Reduce the left-hand ladder toward its source.
    left = cap(2)+wire(32.68,True)
    left = parallel(left+wire(71.7-53.3),cap(5)+wire(14.38,True))
    left = parallel(left+wire(135.8-71.7),cap(6)+wire(35,True))
    left = parallel(left+wire(202.3-135.8),cap(3)+wire(30.93,True))
    right = wire(355.7-277)+wire(25.38,True)+cap(4)
    return parallel(parallel(cap(0),cap(1)),parallel(left+wire(277-202.3),right))

def loop(f,z,vin,vout,amps,fs,l,g):
    # g=1 uses the resistive load in the note. g=0 approximates fixed LDO currents.
    x = 1j*f
    fp = vin*fs/(np.pi*(4356000*l+vin-2*vout))
    ea = 352000*(1+x/10600)/((1+x/1.2)*(1+x/275000))
    return ea/(1+x/fp)/(g*amps+vout/z)

def cross(f,h):
    db = 20*np.log10(abs(h))
    k, = np.flatnonzero(np.diff(db>0))
    assert db[0]>0 and db[-1]<0
    w = db[k]/(db[k]-db[k+1])
    fc = f[k]*(f[k+1]/f[k])**w
    phase = np.unwrap(np.angle(h))*180/np.pi
    return fc/1000,180+phase[k]*(1-w)+phase[k+1]*w

def sweep(n):
    f = np.geomspace(100,500e3,n)
    s = 2j*np.pi*f
    # Check transfer normalization against the single-capacitor algebra.
    z = .0025+1/(s*105.6e-6)
    h = loop(f,z,24,5,3,1.2e6,3.3e-6,1)
    assert np.allclose(z/(5+3*z),(1+s*.0025*105.6e-6)/(3*(1+s*(5/3+.0025)*105.6e-6)))
    result = {}
    for name,c in [("base",typ),("C11-10",typ.copy()),("plus47",typ)]:
        if name=="C11-10":
            c[1]=9.5
        for corner,values in [("low",c*low/typ),("typ",c),("high",c*1.3)]:
            for nh in (.1,.5,1.):
                zp = port(s,values,nh)
                if name=="plus47":
                    zp = 1/(1/zp+1/(.05+2e-9*s+1/(s*47e-6)))
                for vin,vo,fs,l,g in product((8.,12.,15.5),(3.908,4.,4.093),
                                           (1.,1.2,1.35),(2.64,3.3,3.96),(0,1)):
                    key = (name,corner,nh,vin,vo,fs,l,g)
                    result[key]=cross(f,loop(f,zp,vin,vo,1.305,fs*1e6,l*1e-6,g))
    return result,cross(f,h)

a,_ = sweep(500)
b,ref = sweep(1500)
assert a.keys()==b.keys()
assert np.max(np.abs(np.array(list(a.values()))-np.array(list(b.values()))))<.01
print("TI 24/5 V, 105.6 uF, ESR assumption 2.5 mOhm, kHz/deg",np.round(ref,2))
print("P4V0 | model only |",len(b),"cases | single crossing 100 Hz to 500 kHz")
for name in ("base","C11-10","plus47"):
    d = {k:v for k,v in b.items() if k[0]==name}
    nom = d[name,"typ",.5,12.,4.,1.2,3.3,1]
    vals=np.array(list(d.values()))
    print(name,"nominal kHz/deg",np.round(nom,2),"min",vals.min(axis=0).round(2),
          "max",vals.max(axis=0).round(2),"PM <45",sum(vals[:,1]<45))
    print("Lowest phase margin at variant, C, nH/mm, Vin, Vo, MHz, uH, load factor",
          min(d,key=lambda k:d[k][1]))

# Closed-loop incremental load response. Include the common portion of each trunk segment.
def pulse(c,nh,cutoff):
    n = 8192
    f = np.fft.rfftfreq(n, .25e-6)
    s = 2j*np.pi*f
    x = np.array([53.3,202.3,355.7,71.7,135.8])-277
    branch = np.array([32.68,30.93,25.38,14.38,35.])
    shared = np.minimum(abs(x[:,None]),abs(x))*(x[:,None]*x>0)
    def line(area):
        return .01724*1.1965/(1000*area)+s[:,None,None]*nh*1e-9
    wires = shared*line(5*.0152)+np.diag(branch)*line(1.85*.035)
    sc = s[:,None]*c*1e-6
    y = sc/(1+sc*(.005+s[:,None]*2e-9))
    transfer = np.linalg.inv(np.eye(5)+wires*y[:,None,2:])
    gains = transfer.sum(axis=2)
    yp = y[:,:2].sum(axis=1)+(y[:,2:]*gains).sum(axis=1)
    assert np.allclose(1/yp[1:],port(s[1:],c,nh))
    # Current-source loads, 12 V input. Disturb all four feeds together.
    control = loop(f,1.,12.,4.,0,1.2e6,3.3e-6,0)
    load = np.array([.25,.25,.25,.25,0])
    # 500 us pulse, two 10 us real poles, band-limited to the model range.
    waveform = np.zeros(n)
    waveform[1000:3000]=1
    spectrum = np.fft.rfft(waveform)/(1+s*10e-6)**2
    spectrum[f>cutoff]=0
    current = np.linalg.solve(np.eye(5)+y[:,2:,None]*wires,
                              np.broadcast_to(load,(len(f),5))[...,None])[...,0]
    source = -current.sum(axis=1)/(yp+control)
    far = source*gains[:,0]-(wires[:,0,:]*current).sum(axis=1)
    return np.fft.irfft(spectrum*np.array([source,far]))*1000

print("Simultaneous +250 mA/feed | nominal C, 0.5 nH/mm | TP5 and U3 input mV")
for name,c in [("base",typ),("C11-10",typ.copy())]:
    if name=="C11-10":
        c[1]=9.5
    wave=pulse(c,.5,500e3)
    print(name,"min",wave.min(axis=1).round(2),"max",wave.max(axis=1).round(2),
          "max waveform change at 300 kHz cutoff mV",round(float(abs(wave-pulse(c,.5,300e3)).max()),2))
