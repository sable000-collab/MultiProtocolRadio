"""KiCad 10. Compare all service nets, including branches and source segments."""
import collections
import math
from pathlib import Path
import sys
import pcbnew as pcb

def measure(path):
    board = pcb.LoadBoard(str(path))
    nets = {board.FindFootprintByReference("J3").FindPadByNumber(str(i)).GetNetname():i for i in range(2,10)}
    rows = []
    for name, pin in nets.items():
        vias = 0
        groups = collections.defaultdict(list)
        for t in board.GetTracks():
            if t.GetNetname() not in (name, name + "_SRC"):
                continue
            if isinstance(t, pcb.PCB_VIA):
                vias += 1
                continue
            a,b = t.GetStart(),t.GetEnd()
            dx,dy = b.x-a.x, b.y-a.y
            div = math.gcd(dx,dy)
            dx,dy = dx//div,dy//div
            if dx < 0 or (dx == 0 and dy < 0):
                dx,dy = -dx,-dy
            key = (t.GetLayer(),dx,dy,a.x*dy-a.y*dx)
            groups[key].append(sorted((p.x*dx+p.y*dy for p in (a,b))))
        length = 0
        spans = 0
        for (layer,dx,dy,c), intervals in groups.items():
            end = -math.inf
            for start,stop in sorted(intervals):
                spans += start > end
                length += max(0,stop-max(start,end))/math.hypot(dx,dy)/1e6
                end = max(end,stop)
        rows.append((pin,name.split("AUX_")[1],length,vias,spans))
    print(path)
    for pin,n,d,k,s in rows:
        print(f"{pin} {n:8s} {d:7.2f} {k:2d} {s:3d}")
    print("total %.2f mm, %d vias, %d spans" % tuple(sum(z[i] for z in rows) for i in (2,3,4)))

if __name__ == "__main__":
    for path in sys.argv[1:] or Path("project").glob("*.kicad_pcb"):
        measure(path)
