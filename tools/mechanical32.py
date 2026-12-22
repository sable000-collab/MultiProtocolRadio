"""Run with KiCad 10 system Python at repository root. Review geometry only."""
from pathlib import Path
from itertools import combinations
import csv
import math
import pcbnew as p

if not __debug__:
    raise SystemExit("Assertions required")
board=p.LoadBoard(str(next(Path("project").glob("*.kicad_pcb"))))
parts={f.GetReference():f for f in board.GetFootprints()}
assert all(f.GetLayer()==p.F_Cu for f in parts.values())

def xy(v):
    return round(v.x/1e6-24,5),round(174-v.y/1e6,5)

def box(obj):
    b=obj.GetBoundingBox()
    x,t=xy(b.GetOrigin())
    u,y=xy(b.GetEnd())
    return x,y,u,t

def envelope(f,layer):
    shapes=[box(g) for g in f.GraphicalItems() if g.GetLayer()==layer and hasattr(g,"GetStart")]
    if shapes:
        return tuple(op(vals) for op,vals in zip((min,min,max,max),zip(*shapes)))

def distance(a,b):
    x,y,u,v=a
    l,d,r,t=b
    return math.hypot(max(x-r,l-u,0),max(y-t,d-v,0))

def point(x,y):
    return x,y,x,y

def nearest(q,objects,exclude=""):
    return min((distance(q,b),r) for r,b in objects if r!=exclude)

def pad(r,n):
    return parts[r].FindPadByNumber(str(n))

edges=board.GetBoardEdgesBoundingBox()
assert xy(edges.GetOrigin())==(-.025,74.025) and xy(edges.GetEnd())==(372.025,-.025)
holes={f"H{i+1}":(x,y) for i,(y,x) in enumerate((y,x) for y in (69,5) for x in (5,101,271,367))}
courts={r:envelope(f,p.F_CrtYd) for r,f in parts.items()}
assert {r for r,b in courts.items() if b is None}==set(holes)
courts={r:b for r,b in courts.items() if b}
pads=[(r,box(a)) for r,f in parts.items() for a in f.Pads()]
bottom=[(r,box(a)) for r,f in parts.items() for a in f.Pads()
        if a.GetDrillSize().x or a.IsOnLayer(p.B_Mask) or a.IsOnLayer(p.B_Cu)]
bottom.extend(("via" if isinstance(t,p.PCB_VIA) else t.GetNetname(),box(t))
              for t in board.GetTracks() if t.IsOnLayer(p.B_Cu))
assert not any(t.GetLayer() in (p.B_Mask,p.B_SilkS) for t in board.GetDrawings())
print("Finished 372 x 74 mm, all footprints on top. Coordinates from lower left, +Y up.")
records=[]
def record(kind,ref,x,y,size,role):
    records.append((kind,ref,x,y,size,role))
for r,(x,y) in holes.items():
    a,=parts[r].Pads()
    assert xy(a.GetPosition())==(x,y) and a.GetAttribute()==p.PAD_ATTRIB_NPTH
    assert a.GetDrillSize().x==a.GetDrillSize().y==3400000
    dist,other=nearest(point(x,y),courts.items(),r)
    clear=min(dist,nearest(point(x,y),pads+bottom,r)[0],x,y,372-x,74-y)-3.5
    assert clear>=.8
    print(r,"nearest courtyard",other,"center distance",round(dist,3),"remaining incl board edge",round(clear,3))
    record("Existing NPTH",r,x,y,"D3.4","D7 insulated bearing screen")

assert [xy(pad("J1",n).GetPosition()) for n in (1,2,3)]==[(359,16.5),(365,16.5),(362,21.2)]
assert all(a.GetDrillSize().x==1600000 for a in parts["J1"].Pads())
assert {xy(a.GetPosition()) for a in parts["J2"].Pads() if a.GetAttribute()==p.PAD_ATTRIB_NPTH}=={(6.28,18.64),(6.28,12.86)}
assert xy(pad("J3",1).GetPosition())==(58.78,6.55)
for r,expected in [("J1",(358.3,12.,372.7,21.)),("J2",(0.,11.28,7.35,20.22))]:
    bounds=envelope(parts[r],p.F_Fab)
    # Account for 0.10 mm drawing strokes.
    assert all(math.isclose(a+b,c,abs_tol=.001) for a,b,c in zip(bounds,(.05,.05,-.05,-.05),expected))
    print(r,"F.Fab body",expected)
for r,q in {"J1":(372,10.5,382,22.5),"J2":(-10,9.75,0,21.75),
            "J3":(42.7,.28,64.7,10.28)}.items():
    d,other=nearest(q,courts.items(),r)
    assert d>0 and all(distance(q,point(x,y))>3.5 for x,y in holes.values())
    print(r,"access box",q,"nearest other courtyard",other,round(d,3))
for r,x in [("J4",351),("J5",21),("J6",186)]:
    assert xy(parts[r].GetPosition())==(x,66)
    q=(x-2.5,63.5,x+2.5,74)
    d,other=nearest(q,courts.items(),r)
    assert d>0
    print(r,"5 mm straight cable lane, nearest courtyard",other,round(d,3))
for r in ("J7","J8","J9"):
    pinpoints=[xy(pad(r,n).GetPosition()) for n in range(1,7)]
    assert all(math.isclose(math.dist(a,b),2.54) for a,b in zip(pinpoints,pinpoints[1:]))
    assert all(pad(r,n).GetDrillSize().x==1000000 for n in range(1,7))
    d,other=nearest(courts[r],courts.items(),r)
    assert d>1
    print(r,"courtyard to",other,round(d,3))

# Process concept, never added to the production outline or placement data.
for r,x,y in [("FM1",20,-7),("FM2",352,-7),("FM3",20,81),
              ("TH1",8,-7),("TH2",364,-7),("TH3",8,81),("TH4",364,81)]:
    rail_start=-12 if y<0 else 76
    assert min(x,372-x,y-rail_start,rail_start+10-y)-1>=3.35
    record("Rail fiducial" if r[0]=="F" else "Rail tooling",r,x,y,
           "D1 Cu D2 mask" if r[0]=="F" else "D2 NPTH","Disposable only")
assert min(math.dist(a[2:4],b[2:4]) for a,b in combinations(records[8:],2))>=12
tabs=(14,76,135,163,215,253,305,355)
for y in (0,74):
    for x in tabs:
        q=(x-2,y,x+2,y)
        d,other=nearest(q,courts.items())
        assert d>4 and min(distance(q,point(i,j)) for i,j in holes.values())>7
        record("Routed bridge","TAB"+str(len(records)-14),x,y,"4 x 2",f"Nearest courtyard {other} at {d:.2f} mm")
print("16 candidate bridges, maximum pitch",max(b-a for a,b in zip(tabs,tabs[1:])),"mm")
for r in ("R77","R78"):
    y=min(box(a)[1] for a in parts[r].Pads())
    assert y>=.84
    print(r,"pad edge",round(y,3),"mm from lower edge")
for i,(x,y) in enumerate([(10,43),(78,43),(142,31),(193,31),(234,31),(285,34),(340,43)],1):
    d,other=nearest(point(x,y),bottom)
    assert d>4.5
    record("Underside support",f"S{i}",x,y,"D4 tip",f"Residual gap {d-2:.2f} mm to {other}")
    print("Support",i,x,y,"residual gap",round(d-2,3),other)
with open("docs/design/Fixture32.csv","w",newline="") as out:
    w=csv.writer(out,lineterminator="\n")
    w.writerow(("Review feature","ID","X_mm","Y_mm","Size_mm","Note"))
    w.writerows(records)

svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 652" width="1600" height="652">',
     '<rect width="1600" height="652" fill="#112434"/>',
     '<g font-family="sans-serif" fill="#eff7fc">',
     '<text x="56" y="47" font-size="28" font-weight="bold">TriLink A03   /   Single-board assembly fixture</text>',
     '<text x="56" y="80" font-size="19">Top view · 372 × 74 mm finished · 372 × 98 mm concept including rails · review only</text>',
     '<g transform="translate(56 454) scale(4 -4)">']
def rect(q,color):
    l,d,r,t=q
    svg.append(f'<rect x="{l:.4f}" y="{d:.4f}" width="{r-l:.4f}" height="{t-d:.4f}" fill="{color}"/>')
def dot(x,y,r,color):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
def label(x,y,s,color="#ffffff"):
    svg.append(f'<text transform="translate({x} {y}) scale(1 -1)" font-size="3.6" font-weight="bold" text-anchor="middle" fill="{color}">{s}</text>')
rect((0,0,372,74),"#194650")
for y in (-12,76):
    rect((0,y,372,y+10),"#356476")
for r,q in courts.items():
    rect(q,"#70cebc" if r.startswith("J") else "#48737b")
for r in ("J4","J5","J6"):
    x,_=xy(parts[r].GetPosition())
    rect((x-2.5,68,x+2.5,74),"#70cebc")
for kind,r,x,y,size,note in records:
    if r.startswith("H"):
        dot(x,y,3.5,"#e3edf2")
        dot(x,y,1.7,"#112434")
        label(x+(-7 if x==367 else 7),y-1.25,r)
    elif r.startswith("S"):
        dot(x,y,2,"#ffbd67")
        label(x,y+3.2,r,"#ffe0a7")
    elif r.startswith("TAB"):
        rect((x-2,y-2 if y==0 else y,x+2,y if y==0 else y+2),"#f28373")
    elif r.startswith("F"):
        dot(x,y,1,"#112434")
        dot(x,y,.5,"white")
    else:
        dot(x,y,1,"#112434")
for r,x,y in [("J1",365,15),("J2",4,14.5),("J3",53,4),("J4",351,58),
              ("J5",21,58),("J6",186,58),("J7",356,42.5),("J8",26,42.5),("J9",169,54)]:
    label(x,y,r,"#112434" if r in ("J1","J2","J3","J7","J8") else "white")
svg.append('</g>')
for x,color,name in [(56,"#70cebc","Connectors"),(304,"#ffbd67","Underside supports"),(655,"#f28373","Router bridges"),(950,"#e3edf2","Mounting holes"),(1250,"#48737b","Other courtyards")]:
    svg.append(f'<rect x="{x}" y="542" width="16" height="16" fill="{color}"/><text x="{x+27}" y="557" font-size="19">{name}</text>')
svg+=['<text x="56" y="607" font-size="18" fill="#b5ceda">Remove rails before fitting J1, J3 and J7–J9. Supports are shown through the board. Use Fixture32.csv for coordinates.</text>','</g></svg>']
Path("docs/Fixture32.svg").write_text("\n".join(svg)+"\n")
