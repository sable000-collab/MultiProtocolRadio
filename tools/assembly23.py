"""Generate review files from the current board and BOM with KiCad 10 system Python."""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
import re
import subprocess
import tempfile

import pcbnew as pcb

if not __debug__:
    raise SystemExit("Run with assertions enabled")

src = Path("project/SABLE-A03-09.kicad_pcb")
out = Path("assembly")
board = pcb.LoadBoard(str(src))
build = Path("build/assembly23")
build.mkdir(parents=True, exist_ok=True)

def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write(name, header, rows):
    with (out/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def cli(*args):
    subprocess.run(["kicad-cli","pcb",*map(str,args)], check=True, stdout=subprocess.DEVNULL)

def index(path):
    data = read(path)
    result = {a["Ref"]:a for a in data}
    assert len(result)==len(data), path
    return result

bom = index(Path("project/BOM.csv"))
placement = index(Path("project/Placement21.csv"))
parts = {}
for row in read(out/"Candidates23.csv"):
    for ref in row["References"].split():
        assert ref not in parts and row["Candidate MPN"]
        parts[ref] = row
fit = {r for r,v in bom.items() if v["Assembly"]=="FIT"}
assert set(parts)==fit and set(bom)==set(placement)
for name, flags in (("all",[]),("smt",["--smd-only"])):
    cli("export","pos","--units","mm","--format","csv","--exclude-dnp",*flags,"-o",build/(name+".csv"),src)
pos = index(build/"all.csv")
smt = index(build/"smt.csv")
assert set(pos)==fit and fit-set(smt)=={"J1","J3","J7","J8","J9"}
assert len(smt)==212 and len(fit)==217
origin = board.GetBoardEdgesBoundingBox()
print("Board outline including stroke (mm)",origin.GetWidth()/1e6,origin.GetHeight()/1e6)
cpl, manual, omitted, offsets, first = [], [], [], [], []
groups = defaultdict(list)
for ref, row in bom.items():
    f = board.FindFootprintByReference(ref)
    assert f and f.GetValue()==row["Value"] and f.GetFPIDAsString()==row["KiCad footprint"], ref
    assert f.IsDNP()==(row["Assembly"]=="DNP"), ref
    if ref not in fit:
        omitted.append((ref,row["Assembly"],row["Value"],row["Specification"]))
        continue
    item = parts[ref]
    x,y,angle = [float(pos[ref][k]) for k in ("PosX","PosY","Rot")]
    p = placement[ref]
    assert abs(x-24-float(p["X_mm"]))<.001 and abs(y+174-float(p["Y_up_mm"]))<.001, ref
    assert abs(math.remainder(angle-float(p["deg"]),360))<.001, ref
    assert pos[ref]["Side"]=="top" and pos[ref]["Package"]==row["KiCad footprint"].split(":")[1],ref
    if ref not in smt:
        manual.append((ref,item["Manufacturer"],item["Candidate MPN"],row["KiCad footprint"]))
        continue
    assert smt[ref]==pos[ref]
    cpl.append((ref,f"{x:.6f}",f"{y:.6f}","Top",f"{angle%360:g}"))
    groups[(item["Manufacturer"],item["Candidate MPN"],pos[ref]["Package"])].append(ref)
    if ref.startswith(("U","D","J")) or ref=="C4":
        pin = "A1" if ref=="J2" else "1"
        pad = f.FindPadByNumber(pin)
        assert pad,ref
        point = pad.GetPosition()
        first.append((ref,pin,pad.GetNetname(),round(point.x/1e6-x,5),
                      round(-point.y/1e6-y,5),angle%360))
    boxes = [a.GetBoundingBox() for a in f.Pads() if a.IsOnLayer(pcb.F_Paste)]
    dx = (min(a.GetLeft() for a in boxes)+max(a.GetRight() for a in boxes))/2e6-x
    dy = -(min(a.GetTop() for a in boxes)+max(a.GetBottom() for a in boxes))/2e6-y
    if math.hypot(dx,dy)>.05:
        offsets.append((ref,round(dx,4),round(dy,4)))
assert len(omitted)==50 and set(bom)=={f.GetReference() for f in board.GetFootprints() if not f.GetReference().startswith("H")}
print("FIT",len(fit),"SMT",len(cpl),"separate THT",len(manual),"excluded",dict(Counter(x[1] for x in omitted)))
print("Paste bounds center minus anchor (mm, +Y up), inspect without auto-shift:",offsets)

# Compare plotted apertures by primitive and position. D codes can be renumbered.
def flashes(path):
    data = path.read_text()
    assert "%FSLAX46Y46*%" in data and "%MOMM*%" in data and "D01*" not in data and "G36*" not in data
    definitions = dict(re.findall(r"^%ADD(\d+)(\D.*)\*%$",data,re.M))
    result = Counter()
    ref = ""
    for line in data.splitlines():
        if line.startswith("%TO.C,"):
            ref = line[6:-2]
        if line=="%TD*%":
            ref = ""
        if re.fullmatch(r"D\d+\*",line):
            tool = definitions[line[1:-1]]
        if line.endswith("D03*"):
            assert ref
            result[ref,tool,line]+=1
    return result

def plot(pcbfile,folder,layers):
    cli("export","gerbers","--no-protel-ext","-l",layers,"-o",folder,pcbfile)
    return folder/(src.stem+"-F_Paste.gbr")

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    before = flashes(plot(src,work/"raw","F.Paste"))
    dnp = {r for r,_,_ in before if r not in fit}
    assert dnp=={"R82","R83","R91","R92","C63","C64"}
    for ref in dnp:
        fp = board.FindFootprintByReference(ref)
        assert fp.IsDNP()
        for pad in fp.Pads():
            layers = pad.GetLayerSet()
            layers.RemoveLayer(pcb.F_Paste)
            pad.SetLayerSet(layers)
    temp = work/src.name
    pcb.SaveBoard(str(temp),board)
    after = flashes(plot(temp,work/"base","F.Cu,F.Mask,F.Paste"))
    assert after==Counter({k:v for k,v in before.items() if k[0] in fit})
    assert {r for r,_,_ in after}==set(smt)
    assert sum(before.values())-sum(after.values())==12
    print("DNP paste removed",sorted(dnp),"raw",sum(before.values()),"base",sum(after.values()),"unique",len(after))
    for layer in ("F.Cu","F.Mask"):
        plot(src,work/"raw",layer)
        def content(folder):
            path = work/folder/(src.stem+'-'+layer.replace('.','_')+'.gbr')
            return [l for l in path.read_text().splitlines() if not l.startswith(('%TF.CreationDate','G04 Created'))]
        assert content("raw")==content("base"),layer
    print("Front copper and mask plot commands unchanged")
    for path in (work/"base").glob("*.gbr"):
        (build/path.name).write_bytes(path.read_bytes())

write("CPL23-review.csv",["Designator","Mid X","Mid Y","Layer","Rotation"],cpl)
def grouped():
    for (make,mpn,package),refs in sorted(groups.items()):
        notes = sorted({" ".join((bom[r]["Value"],bom[r]["Specification"])).strip() for r in refs})
        yield (" / ".join(notes),",".join(refs),package,make,mpn,len(refs))
write("BOM23-review.csv",["Comment","Designator","Footprint","Manufacturer","Manufacturer Part Number","Quantity"],grouped())
write("Orientation23.csv",["Ref","Pad","Net","Pad dx mm","Pad dy mm","KiCad CCW deg"],first)
write("THT23.csv",["Designator","Manufacturer","Candidate MPN","Footprint"],manual)
write("Excluded23.csv",["Designator","Status","Value","Specification"],omitted)
print("Candidate MPN count",len({r["Candidate MPN"] for r in parts.values()}),"SMT groups",len(groups))
