"""Read the saved KiCad 10 board after refill. All xy in board mm, origin lower left."""
import csv
import math
import re
from pathlib import Path
import pcbnew as pcb

if not __debug__:
    raise SystemExit("Assertions required")
path,=Path("project").glob("*.kicad_pcb")
b=pcb.LoadBoard(str(path))
stack=path.read_text().split("(stackup",1)[1].split('(layer "B.Paste"',1)[0]
def values(field):
    return [float(v) for v in re.findall(r"\("+field+r" ([\d.]+)\)",stack)]
th=values("thickness")
assert th==[.01524,.035,.0994,.0152,.55,.0152,.1088,.0152,.55,.0152,.0994,.035,.01524]
assert values("epsilon_r")==[4.1,4.6,4.16,4.6,4.1]
print("Stack excluding masks mm",round(sum(th[1:-1]),5),"L1-L2 um",th[2]*1000)
layers=(pcb.F_Cu,pcb.In1_Cu,pcb.In3_Cu)
fills={l:[z.GetFilledPolysList(l) for z in b.Zones() if z.GetLayer()==l
          and z.GetNetname()=="GND" and not z.GetIsRuleArea()] for l in layers}
def xy(v):
    return round(v.x/1e6-24,6),round(174-v.y/1e6,6)
def ground(l,x,y):
    q=pcb.VECTOR2I(round((x+24)*1e6),round((174-y)*1e6))
    return any(poly.Contains(q) for poly in fills[l])
def pin(r,n):
    return b.FindFootprintByReference(r).FindPadByNumber(str(n))
rf=[("U15","33","J4","1"),("U19","33","J5","1"),("U23","3","R103","1"),("R103","2","J6","1")]
usb=["/05 - USB-C/PORT_DM","/05 - USB-C/PORT_DP","USB_DM","USB_DP"]
tracks=list(b.GetTracks())
def items(net):
    return [t for t in tracks if t.GetNetname()==net]
def via(t):
    return isinstance(t,pcb.PCB_VIA)
assert b.FindFootprintByReference("R103").GetValue()=="0"
assert all(b.FindFootprintByReference(r).IsDNP() for r in ("C63","C64"))
rf_nets=[]
for r,n,s,m in rf:
    a,c=pin(r,n),pin(s,m)
    net=a.GetNetname()
    assert c.GetNetname()==net and net not in rf_nets
    rf_nets.append(net)
    pts=[xy(a.GetPosition()),xy(c.GetPosition())]
    ts=items(net)
    assert all(not via(t) and t.GetLayer()==pcb.F_Cu and t.GetWidth()==150000 for t in ts)
    segs=sorted(tuple(sorted((xy(t.GetStart()),xy(t.GetEnd())))) for t in ts)
    assert all(i[0]==j[0]==pts[0][0] for i,j in segs)
    assert segs[0][0]==pts[0] and segs[-1][-1]==pts[1]
    assert all(i[-1]==j[0] for i,j in zip(segs,segs[1:]))
    print(net,r+"."+n,s+"."+m,"F.Cu mm",round(math.dist(*pts),4))
cross=[t for t in items(usb[0]) if via(t)]
assert {xy(v.GetPosition()) for v in cross}=={(8.9,16.920001),(9.,15.36)}
for net in usb:
    ts=items(net)
    assert all(t in cross if via(t) else t.GetWidth()==170000 and
               (t.GetLayer()==pcb.F_Cu or (t.GetLayer()==pcb.In2_Cu and net==usb[0])) for t in ts)
    print(net,"total etched centerlines incl branches mm",
          round(sum(t.GetLength() for t in ts if not via(t))/1e6,4),"vias",sum(map(via,ts)))

# Check individual centerlines and both edges. Classify missing samples by distance to B7 vias.
for net in rf_nets+usb:
    count=miss=0
    for t in items(net):
        if via(t):
            continue
        x,y=xy(t.GetStart())
        u,v=xy(t.GetEnd())
        length=math.hypot(u-x,v-y)
        n=math.ceil(length/.025)
        for i in range(n+1):
            for k in (-1,0,1):
                offset=k*t.GetWidth()/2e6
                a=x+(u-x)*i/n-offset*(v-y)/length
                c=y+(v-y)*i/n+offset*(u-x)/length
                for l in (layers[1:] if t.GetLayer()==pcb.In2_Cu else layers[1:2]):
                    count+=1
                    if not ground(l,a,c):
                        miss+=1
                        assert net==usb[0] and min(math.dist((a,c),xy(j.GetPosition())) for j in cross)<.46,(net,a,c)
    print(net,"reference samples",count,"inside B7 antipads",miss)
gnds=[t for t in tracks if via(t) and t.GetNetname()=="GND"]
for v in cross:
    q=xy(v.GetPosition())
    nearest=min((math.dist(q,xy(t.GetPosition())),xy(t.GetPosition())) for t in gnds)
    print("B7 via",q,"nearest ground via",nearest[1],round(nearest[0],3),"mm")
    assert nearest[0]<2.2

# Representative sections only. Scan zone fills, not solder lands, vias or isolated tracks.
def scan(x,y,dx,dy,half):
    for j in range(0,1601,5):
        a=half+j/1000
        if ground(pcb.F_Cu,x+dx*a,y+dy*a):
            return j
    return None
rows=[]
for r,n,s,m in rf:
    x,y=xy(pin(r,n).GetPosition())
    stop=xy(pin(s,m).GetPosition())[1]
    for j in range(math.ceil(y*10),math.floor(stop*10)+1):
        rows.append([r+"-"+s,x,j/10,scan(x,j/10,-1,0,.075),scan(x,j/10,1,0,.075)])
for net,x1,x2 in [(usb[0],12.99,16.6),(usb[2],19.54,29.65)]:
    for rail,y in [(net,15.54),(net[:-1]+"P",15.96)]:
        assert any(not via(t) and xy(t.GetStart())[1]==xy(t.GetEnd())[1]==y and
                   xy(t.GetStart())[0]<=x1 and xy(t.GetEnd())[0]>=x2 for t in items(rail))
    for j in range(math.ceil(x1*10),math.floor(x2*10)+1):
        rows.append([net,j/10,15.75,scan(j/10,15.75,0,-1,.295),scan(j/10,15.75,0,1,.295)])
    print(net,"common run mm",round(x2-x1,3))
for name in dict.fromkeys(row[0] for row in rows):
    subset=[row for row in rows if row[0]==name]
    target=250 if name in usb else 200
    close=sum(all(v is not None and abs(v-target)<=5 for v in row[-2:]) for row in subset)
    print(name,"both side fills within 5 um of nominal",close,"of",len(subset))
with Path("checks/Sections33.csv").open("w",newline="") as f:
    out=csv.writer(f,lineterminator="\n")
    out.writerow(["Section","X_mm","Y_mm","MinusSide_um","PlusSide_um"])
    out.writerows(rows)
