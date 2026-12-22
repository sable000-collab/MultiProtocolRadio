"""Measure KiCad 10 X2 pad flashes. Not a general-purpose Gerber reader."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import math
import re
import sys

if not __debug__:
    raise SystemExit('Assertions required')
focus = ('U14','U15','U19','U23')
folder = Path(sys.argv[1])
baseline = sys.argv[2:] == ["--step21"]

@dataclass(frozen=True)
class Flash:
    ref: str
    pad: str
    x: float
    y: float
    w: float
    h: float
    r: float

    def gap(self, other):
        radius = self.r + other.r
        dx = abs(self.x-other.x) - (self.w+other.w)/2 + radius
        dy = abs(self.y-other.y) - (self.h+other.h)/2 + radius
        return math.hypot(max(dx,0),max(dy,0))-radius

    def area(self):
        return self.w*self.h - (4-math.pi)*self.r**2

    def ratio(self, thickness):
        perimeter = 2*(self.w+self.h) - (8-2*math.pi)*self.r
        return self.area()/(perimeter*thickness)

def read(layer):
    path, = folder.glob('*-F_'+layer+'.gbr')
    data = path.read_text()
    assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data
    flashes, regions, apertures = [], [], {}
    ref = pin = ''
    for line in data.splitlines():
        m = re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line)
        if m:
            code,shape,params = m.groups()
            apertures[code] = shape,list(map(float,params.split('X')))
        if line.startswith(('%TO.C,','%TO.P,')):
            fields = line[1:-2].split(',')
            ref = fields[1]
            pin = fields[2] if fields[0]=='TO.P' else ''
        if line == '%TD*%':
            ref = pin = ''
        if line == 'G36*':
            regions.append(ref)
        if re.fullmatch(r'D\d+\*',line):
            active = line[1:-1]
        if not line.endswith('D03*') or (layer=='Cu' and ref not in focus):
            continue
        x,y = re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line).groups()
        shape,d = apertures[active]
        if shape in ('R','O'):
            w,h = d
            r = 0 if shape=='R' else min(w,h)/2
        elif shape=='C':
            w=h=d[0]
            r=w/2
        else:
            assert shape=='RoundRect' and len(d)==10 and d[-1]==0
            r=d[0]
            xs,ys = d[1:9:2],d[2:9:2]
            assert len(set(xs))<=2 and len(set(ys))<=2
            w,h = max(xs)-min(xs)+2*r,max(ys)-min(ys)+2*r
        flashes.append(Flash(ref,pin,int(x)/1e6,int(y)/1e6,w,h,r))
    if layer=='Paste':
        assert not regions and 'D01*' not in data and all(a.ref for a in flashes)
    if layer=='Mask':
        assert not set(focus).intersection(regions)
        print('Mask regions excluded from flash screen:',regions)
    return flashes

cu, mask, paste = map(read,('Cu','Mask','Paste'))
print(f'Mask flashes {len(mask)}, paste flashes {len(paste)}')
def web(a):
    return min(x.gap(y) for x,y in combinations(a,2))
for ref in focus:
    c,m,p = [[a for a in layer if a.ref==ref] for layer in (cu,mask,paste)]
    expected = {'U14':65,'U15':36,'U19':36,'U23':48}[ref]
    assert len(c)==len(m)==expected and len(p)==expected+8*(ref=='U14')
    assert set(int(a.pad) for a in c)==set(range(1,expected+1))
    print(f'{ref}: {len(c)} lands, {len(p)} paste apertures')
    print(f'  min gap mm: Cu {web(c):.6f}, mask {web(m):.6f}, paste {web(p):.6f}')
    if ref=='U23' and not baseline:
        assert web(c)>=.16 and web(m)>=.16
        assert all(a.r==.03 for a in c if int(a.pad)<=44)
        assert {a.r for a in p if a.w<.4} in ({.025}, {.081})
        areas = [100*next(t.area() for t in p if (t.x,t.y)==(a.x,a.y))/a.area() for a in c]
        print(f'  U23 paste / copper range: {min(areas):.3f}% to {max(areas):.3f}%')
    for a in c:
        b, = [t for t in m if (a.x,a.y)==(t.x,t.y)]
        margin = .06 if ref=='U14' else 0
        assert all(abs(x-y-margin)<1e-6 for x,y in [(b.w/2,a.w/2),(b.h/2,a.h/2),(b.r,a.r)])
        if ref=='U14' and a.pad=='65':
            center = [t for t in p if abs(t.x-a.x)<2 and abs(t.y-a.y)<2]
            assert {(round(t.x-a.x,5), round(t.y-a.y,5)) for t in center} == {
                (x,y) for x in (-1.5,0,1.5) for y in (-1.5,0,1.5)}
            assert all(t.w==t.h==1 and t.r==0 for t in center)
            print(f'  center: 9 x 1 mm square, 1.5 mm pitch, {900/a.area():.2f}% area')
            continue
        t, = [t for t in p if (a.x,a.y)==(t.x,t.y)]
        if ref=='U23':
            assert abs(t.area()/a.area()-.8)<.001 and t.w<=a.w and t.h<=a.h
        else:
            assert (a.w,a.h,a.r)==(t.w,t.h,t.r)
    for dims,count in Counter(tuple(sorted((a.w,a.h))) for a in p).items():
        one = next(t for t in p if tuple(sorted((t.w,t.h)))==dims)
        print(f'  {count} x {dims} mm, AR at 100/120/125 um:',*(round(one.ratio(z),4) for z in (.1,.12,.125)))
# Coincident flashes count once for physical openings, e.g. mirrored USB-C contacts.
def unique(flashes):
    return list(dict.fromkeys(flashes))
print('Coincident mask flashes:',len(mask)-len(unique(mask)))
print('Unique paste flashes by component:',len(unique(paste)))
pairs = Counter((a.ref,b.ref,round(a.gap(b),5)) for a,b in combinations(unique(mask),2)
                if abs(a.x-b.x)<(a.w+b.w)/2+.1 and abs(a.y-b.y)<(a.h+b.h)/2+.1
                and a.gap(b)<.099999)
print('Mask flash pairs below 0.100 mm (overlapping shapes may share an opening):')
for k,n in sorted(pairs.items()):
    print(*k, 'count',n)
if not baseline:
    assert all(a.ratio(.10)>=.66 and min(a.w,a.h)>=.15 for a in paste)
for thickness in (.10,.12,.125):
    low = Counter(a.ref for a in paste if a.ratio(thickness)<.66)
    print(f'AR below 0.66 at {thickness:.3f} mm:',dict(sorted(low.items())))
