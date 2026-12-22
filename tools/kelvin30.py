"""KiCad 10 system Python. Inspect the saved fills after refill and DRC."""
from pathlib import Path
import math
import pcbnew as p

if not __debug__:
    raise SystemExit("Assertions required")
b = p.LoadBoard(str(next(Path("project").glob("*.kicad_pcb"))))
zones = list(b.Zones())
vias = [t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
tracks = [t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.F_Cu]

def pad(ref,n):
    return b.FindFootprintByReference(ref).FindPadByNumber(str(n))

def coords(v):
    return v.x/1e6,v.y/1e6

def fills(layer):
    return [z.GetFilledPolysList(layer) for z in zones
            if z.GetLayer()==layer and z.GetNetname()=="GND" and not z.GetIsRuleArea()]

planes = [fills(layer) for layer in (p.In1_Cu,p.In3_Cu)]
front = fills(p.F_Cu)
for i in range(4):
    u,cs,co,r = f"U{i+3}",f"C{13+3*i}",f"C{14+3*i}",f"R{11+2*i}"
    x,y = coords(b.FindFootprintByReference(u).GetPosition())
    sign = 1 if i<2 else -1
    def point(a,c):
        return p.VECTOR2I(round((x+sign*a)*1e6),round((y+sign*c)*1e6))
    def local(v):
        a,c=coords(v)
        return round((a-x)*sign,5),round((c-y)*sign,5)
    def segment(a,c,width,net):
        matches=[t for t in tracks if t.GetNetname()==net and
                 {local(t.GetStart()),local(t.GetEnd())}=={a,c}]
        assert len(matches)==1 and matches[0].GetWidth()==round(width*1e6),(u,a,c)
        return matches[0].GetLength()/1e6
    rail=pad(co,1).GetNetname()
    assert rail==["3V3_THR","3V3_ZW","3V3_ZB","3V3_DIG"][i]
    assert local(pad(co,1).GetPosition())==(-4.45,1.3)
    sense=segment(local(pad(u,10).GetPosition()),(-3.95,.325),.18,rail)
    sense+=segment((-3.95,.325),(-4.45,.825),.18,rail)
    for n,h in [(11,.975),(12,1.625)]:
        segment(local(pad(u,n).GetPosition()),(-4.45,h),.44,rail)
        assert pad(co,1).HitTest(point(-4.45,h))
    assert pad(co,1).HitTest(point(-4.45,.825))
    assert all(pad(q,2).GetNetname()=="GND" for q in (cs,co,r))
    assert pad(cs,1).GetNetname()==pad(r,1).GetNetname()==pad(u,8).GetNetname()
    path=[local(pad(r,2).GetPosition()),local(pad(cs,2).GetPosition()),
          (-6.35,.25),local(pad(co,2).GetPosition())]
    neg=sum(segment(a,c,.45,"GND") for a,c in zip(path,path[1:]))
    assert pad(co,2).HitTest(point(-6.99,.89))
    rules=[z for z in zones if z.GetZoneName()==u+" SET return"]
    assert len(rules)==1 and rules[0].GetLayer()==p.F_Cu and rules[0].GetIsRuleArea()
    # Check the negative feedback leg including both pads up to entry into COUT-.
    box=p.BOX2I(point(-7.04,-4.55),p.VECTOR2I(sign*1420000,sign*4740000))
    box.Normalize()
    assert not any(v.HitTest(box,False) for v in vias)
    assert not any(t.HitTest(box,False) and t.GetNetname()=="GND" and
                   local(t.GetStart()) not in path for t in tracks)
    for a in range(-704,-561,4):
        for c in range(-455,20,4):
            assert not any(poly.Contains(point(a/100,c/100)) for poly in front),(u,a,c)
    for h in (-.66,3.23):
        v,=[v for v in vias if local(v.GetPosition())==(-7.4,h)]
        assert v.GetNetname()=="GND"
        radius=(v.GetDrillValue()+v.GetWidth(p.F_Cu))/4
        for j in range(16):
            t=math.tau*j/16
            q=v.GetPosition()+p.VECTOR2I(round(radius*math.cos(t)),round(radius*math.sin(t)))
            assert all(any(poly.Contains(q) for poly in plane) for plane in planes)
    print(f"{u} {rail} OUTS to {co}.1 {sense:.3f} mm, {r}.2 via {cs}.2 to {co}.2 {neg:.3f} mm")
print("4 local negative sense legs clear of sampled top pour. 8 COUT return vias bonded to GND2/GND4.")
assert pad("R5",2).GetNetname()==pad("C4",1).GetNetname()
assert pad("R5",1).GetNetname()==pad("U2",3).GetNetname()
link,=[t for t in tracks if t.GetNetname()==pad("R5",2).GetNetname()]
assert link.GetWidth()==800000
assert {coords(link.GetStart()),coords(link.GetEnd())}=={coords(pad("R5",2).GetPosition()),coords(pad("C4",1).GetPosition())}
print(f"R5.2 to C4.1 {link.GetLength()/1e6:.3f} mm x 0.80 mm on F.Cu")
