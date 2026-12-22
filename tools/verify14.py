import pcbnew as p,csv,math,glob
b=p.LoadBoard(glob.glob('project/*pcb')[0]);ns={x:n for n,xs in list(csv.reader(open('project/Connections.csv',encoding='utf-8-sig')))[1:] for x in xs.split()}
pads=[]
for r,*_ in list(csv.reader(open('project/Placement14.csv')))[1:]:
 f=b.FindFootprintByReference(r)
 for a in f.Pads():
  if a.GetNumber():
   assert a.GetNetname()==ns[r+'.'+a.GetNumber()],r
   pads.append((r+'.'+a.GetNumber(),a))
print('pad net check',len(pads))
for v in b.GetTracks():
 if not isinstance(v,p.PCB_VIA):continue
 assert v.GetNetname()
 d,k=min((math.hypot(max(0,abs(v.GetPosition().x-a.GetPosition().x)-a.GetBoundingBox().GetWidth()/2),max(0,abs(v.GetPosition().y-a.GetPosition().y)-a.GetBoundingBox().GetHeight()/2))/1e6-v.GetDrillValue()/2e6,k) for k,a in pads)
 assert d >= .12, (k,d,v.GetPosition())

for ref in ('J7','J8','J9'):
 f=b.FindFootprintByReference(ref)
 assert not f.IsDNP()
 ps=[f.FindPadByNumber(str(i)) for i in range(1,7)]
 for pad in ps:
  assert pad.GetAttribute()==p.PAD_ATTRIB_PTH and pad.GetDrillSize().x==1000000
 for a,z in zip(ps,ps[1:]):
  assert abs(math.hypot(a.GetPosition().x-z.GetPosition().x,a.GetPosition().y-z.GetPosition().y)-2540000)<2
 print(ref,'six fitted PTH contacts, 2.54 mm pitch, 1 mm drill PASS')

refs = {f.GetReference() for f in b.GetFootprints()}
placed = {r.split(".")[0] for r, _ in pads}
assert len(placed) == 171 and refs - placed == {f"H{i}" for i in range(1,9)}
assert len(pads) == 597
def terminal(ref, n):
    return b.FindFootprintByReference(ref).FindPadByNumber(str(n)).GetNetname()

assert all(terminal("U1", i) == "/EF_RTN" for i in (6, 8, 17))
assert terminal("U1", 9) == "GND"
assert terminal("U2", 1) == terminal("U2", 4) == "GND"
assert terminal("U2", 5) == terminal("L2", 1) == terminal("C9", 2)
assert terminal("L2", 2) == terminal("R8", 1) == "P4V0"
for t in b.GetTracks():
    if isinstance(t, p.PCB_VIA):
        assert t.GetDrillValue() >= p.FromMM(.25)
    if t.GetNetname() == terminal("U2", 5):
        assert not isinstance(t, p.PCB_VIA) and t.GetLayer() == p.F_Cu
for i, rail in enumerate(("DIG", "THR", "ZW", "ZB")):
    assert terminal("R" + str(18 + 2*i), 1) == "3V3_" + rail
    assert terminal("U" + str(8+i), 5) == "3V3_" + rail
    assert terminal("U7", 10-i) == terminal("C" + str(24+i), 1)
print("PASS via drill and pad clearance, return nets, RT strap, top-only SW and four monitor channels")
