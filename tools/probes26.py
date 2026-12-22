"""Plot verified test point centers in board coordinates with KiCad 10 Python."""
import csv
from pathlib import Path
import pcbnew as p

if not __debug__:
    raise SystemExit("Assertions required")
b=p.LoadBoard("project/SABLE-A03-09.kicad_pcb")
def xy(pos):
    return round(pos.x/1e6-24,3), round(174-pos.y/1e6,3)
nodes={}
with open("project/Connections.csv",encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        for pin in row["Pins"].split():
            nodes[pin]=row["Net"]
pads={}
for f in b.GetFootprints():
    ref=f.GetReference()
    if ref.startswith("TP"):
        pad,=f.Pads()
        assert pad.GetNetname()==nodes[ref+".1"] and pad.IsOnLayer(p.F_Cu)
        pads[int(ref[2:])]=(*xy(pad.GetPosition()),pad.GetNetname().split("/")[-1])
assert set(pads)==set(range(1,36))
with open("docs/design/TestPoints26.csv","w") as file:
    w=csv.writer(file,lineterminator="\n")
    w.writerow(["Point","X mm","Y up mm","Net","Nearest GND TP","Distance mm"])
    for i,(x,y,net) in sorted(pads.items()):
        d,j=min((((x-a)**2+(y-c)**2)**.5,k) for k,(a,c,n) in pads.items() if n=="GND")
        w.writerow([f"TP{i}",x,y,net,f"TP{j}",round(d,2)])
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="895" viewBox="0 0 1600 895">']
def rect(x,y,w,h,col,r=0):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}"/>')
def label(x,y,v,size=16,col="#163647",weight=400,anchor="start"):
    s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{v}</text>')
def dot(x,y,r,col):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
def color(i):
    if pads[i][2]=="GND":return "#b6c6d5"
    return "#ffd17d" if i<=18 else "#74edd6" if i<=26 else "#c6afff"
rect(0,0,1600,895,"#f5f8fa")
label(54,59,"SABLE TriLink   /   Probe map",34,weight=700)
label(1546,54,"A03    •    TOP VIEW    /    372 × 74 mm",18,weight=700,anchor="end")
label(54,95,"USB at left   ·   12 V at right   ·   Antenna edge up   ·   Origin at lower left   ·   Labels show TP numbers",18)
rect(56,126,1488,296,"#113748",9)
for k in range(0,372,25):
    label(56+k*4,445,k,13,anchor="middle")
    for y in range(5,74,10):
        dot(56+k*4,422-4*y,1.2,"#44616b")
for ref in "J1 J2 J3 J4 J5 J6 U1 U2 U3 U4 U5 U6 U7 U14 U15 U19 U23".split():
    x,y=xy(b.FindFootprintByReference(ref).GetPosition())
    label(56+4*x,427-4*y,ref,12,"#a0bbc2",700,"middle")
offset={1:(0,-19),2:(0,26),3:(-12,-17),4:(0,27),5:(-14,26),6:(14,26),
        7:(16,26),8:(-16,26),9:(0,26),10:(16,26),11:(-16,26),12:(0,26),13:(-16,-17),14:(16,-17),15:(0,-17),16:(-12,-16),17:(12,-16),18:(0,-16),19:(-11,-16),20:(-13,27),21:(11,-16),22:(0,27),23:(0,-17),24:(0,27),25:(0,-17)}
for i,(x,y,net) in pads.items():
    X,Y=56+4*x,422-4*y
    dot(X,Y,3,color(i))
    if i<26:
        a,c=offset.get(i,(0,26))
        label(X+a,Y+c,i,14,color(i),700,"middle")
rect(54,480,390,337,"#113748",12)
label(75,514,"USB / UART detail",19,"white",700)
for i in range(26,36):
    x,y,_=pads[i]
    X,Y=93+(x-17)*10.4,752-(y-12)*11.5
    dot(X,Y,5,color(i))
    label(X+(21 if i>=33 else 0),Y+(-11 if i not in (29,33,34,35) else 22 if i==29 else 5),i,14,color(i),700,"middle")
label(75,797,"TP26–35   /   enlarged for clarity",14,"#c6dce2")
for j,(title,start,stop) in enumerate([("INPUT / THREAD",1,10),("RADIOS / DIGITAL",10,19),("SUPERVISOR / USB",19,27),("BRIDGE OUTPUTS",27,36)]):
    X=484+273*j
    label(X,508,title,16,weight=700)
    for i in range(start,stop):
        y=547+(i-start)*31
        rect(X,y-17,55,23,color(i),4)
        label(X+27,y,f"TP{i}",14,weight=700,anchor="middle")
        label(X+66,y,pads[i][2],16)
label(54,863,"Use local GND for probing. Keep scope ground off EF_RTN. VTref is sense only. Coordinates and nearest GND pads are in TestPoints26.csv.",16,weight=700)
Path("docs/Probes26.svg").write_text("\n".join(s+["</svg>"])+"\n")
