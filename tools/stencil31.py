"""Run with KiCad 10 system Python and the assembly23 filtered plots."""
import math
from pathlib import Path
from itertools import combinations
import pcbnew as pcb
from dfm22 import cu, mask, paste, unique, pairs

assert not pairs
assert len(paste)==838 and len(unique(paste))==834
assert not {a.ref for a in paste} & {"C63","C64","R82","R83","R91","R92"}
board=pcb.LoadBoard(str(next(Path("project").glob("*.kicad_pcb"))))
u=board.FindFootprintByReference("U14")
lib=pcb.FootprintLoad(str(Path("project/SABLE.pretty").resolve()),"CP2108_QFN64_9x9_EP4.25")
for i in range(1,65):
    for fp in (lib,u):
        p=fp.FindPadByNumber(str(i))
        assert (p.GetSize().x,p.GetSize().y)==(850000,270000)
        assert p.GetRoundRectCornerRadius()==54000 and p.GetSolderMaskExpansion(pcb.F_Mask)==60000
    a,=[a for a in cu if a.ref=="U14" and a.pad==str(i)]
    assert sorted((round(a.w,6),round(a.h,6)))==[.27,.85] and abs(a.r-.054)<1e-6
    assert math.isclose(a.x,p.GetPosition().x/1e6) and math.isclose(a.y,-p.GetPosition().y/1e6)
m=[a for a in mask if a.ref=="U14"]
gaps=sorted(a.gap(b) for a,b in combinations(m,2) if a.gap(b)<.15)
assert len(gaps)==64 and all(math.isclose(x,.11) for x in gaps[:60]) and min(gaps[60:])>.12
print("U14 row/corner webs um",round(gaps[0]*1000,3),round(gaps[60]*1000,3))
for ref in ("U14","U23"):
    fp=board.FindFootprintByReference(ref)
    tracks=[(t,t.GetEffectiveShape(0)) for t in board.GetTracks() if t.IsOnLayer(0)
            and fp.GetBoundingBox().Intersects(t.GetBoundingBox())]
    for pad in fp.Pads():
        if not pad.GetNumber():
            continue
        shape=pad.GetEffectiveShape(0)
        for t,h in tracks:
            if t.GetNetCode()!=pad.GetNetCode():
                assert not shape.Collide(h,90000+pad.GetSolderMaskExpansion(pcb.F_Mask)),(ref,pad.GetNumber())
    print(ref,"different-net F.Cu tracks and vias clear of 90 um mask buffer")
# Local board frame, origin bottom left, mm. Use aperture boxes including rounded corners.
def box(a):
    return (a.x-24-a.w/2,a.y+174-a.h/2,a.x-24+a.w/2,a.y+174+a.h/2)

step=(176.85,43.60,207.75,69.10)
def classify(a):
    x,y,u,v=step
    l,d,r,t=box(a)
    inside=min(l-x,d-y,u-r,v-t)
    outside=max(l-u,x-r,d-v,y-t)
    assert max(inside,outside)>=2-1e-6,(a.ref,inside,outside)
    return inside>0

thin={a.ref for a in paste if classify(a)}
assert thin==set("C15 C16 C17 C57 C58 C59 C60 J6 R103 R12 R13 U23 U4".split())
assert all(classify(a)==(a.ref in thin) for a in paste)
print("Proposed 100 um rectangle",step,"mm from bottom left, 2 mm aperture keepout")
print("Thin group",sorted(thin))
for foil in (.120,.125):
    assert all(a.ratio(.100 if classify(a) else foil)>=.66 for a in paste)
    print("Minimum nominal AR with outside foil",foil,"mm",
          round(min(a.ratio(.100 if classify(a) else foil) for a in paste),4))
per=[a for a in paste if a.ref=="U23" and min(a.w,a.h)<.4]
assert len(per)==44
print("U23 limiting foil thickness at AR 0.66, um",round(min(a.ratio(1) for a in per)*1000/.66,2))
print("U14 per-pin ideal volume vs original 125 um rectangle, percent",
      [round(100*next(a for a in paste if a.ref=="U14" and a.w<1).area()*t/(.3*.85*.125),2)
       for t in (.1,.12,.125)])
from dataclasses import replace
assert all(sorted([round(a.w,6),round(a.h,6)])==[.25,.30] and a.r==.081 for a in per)
zlib=pcb.FootprintLoad(str(Path("project/SABLE.pretty").resolve()),"ZGM230S_SiP48_6.5mm")
assert sum(p.GetSize().x==300000 and p.GetSize().y==250000 and
           p.GetRoundRectCornerRadius()==81000 and p.IsOnLayer(pcb.F_Paste)
           for p in zlib.Pads())==44
for t in (.120,.125):
    assert all(min(a.w,a.h)/(.1 if classify(a) else t)>=1.5 for a in paste)
stress=min(replace(a,w=a.w-.01,h=a.h-.01).ratio(.105) for a in per)
print("U23 illustrative -10 um on both dimensions at 105 um, fixed radius, AR",round(stress,4))
assert stress>.66
# Draw the production-review inset using the same filtered Gerber coordinates.
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 700" width="880" height="700">',
     '<rect width="880" height="700" fill="#102332"/>',
     '<g font-family="sans-serif" fill="#f3f8fc">',
     '<text x="36" y="42" font-size="24" font-weight="bold">U23   /   Proposed 100 µm stencil region</text>',
     '<text x="36" y="72" font-size="16">Front view · board coordinates in mm · dashed inset marks the 2 mm buffer</text>',
     '<g transform="translate(440 370) scale(18 -18) translate(-192.3 -56.35)">',
     '<rect x="169" y="40.5" width="46.6" height="31.7" fill="#182f42"/>',
     '<rect x="176.85" y="43.6" width="30.9" height="25.5" fill="#123d44" stroke="#5cf5d3" stroke-width=".10"/>',
     '<rect x="178.85" y="45.6" width="26.9" height="21.5" fill="none" stroke="#65a4a8" stroke-width=".06" stroke-dasharray=".3 .2"/>']
for a in unique(paste):
    l,d,r,t=box(a)
    if l<169 or r>215.6 or d<40.5 or t>72.2:
        continue
    color="#ffc96c" if a.ref=="U23" else "#e7f3fa" if classify(a) else "#8297ac"
    svg.append(f'<rect x="{l:.5f}" y="{d:.5f}" width="{a.w}" height="{a.h}" rx="{a.r}" fill="{color}"/>')
svg+=['</g>','<text x="36" y="681" font-size="16">X 176.85–207.75   ·   Y 43.60–69.10   ·   U23 in gold   ·   Review only</text>','</g></svg>']
Path("docs/Stencil31.svg").write_text("\n".join(svg)+"\n")
