import pcbnew as p,csv,math,glob
b=p.LoadBoard(glob.glob('project/*pcb')[0]);ns={x:n for n,xs in list(csv.reader(open('project/Connections.csv',encoding='utf-8-sig')))[1:] for x in xs.split()}
pads=[]
for r,*_ in list(csv.reader(open('project/Placement16.csv')))[1:]:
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
assert len(placed) == 263 and refs - placed == {f"H{i}" for i in range(1,9)}
assert len(pads) >= len(ns)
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

assert len({r for r,_ in pads}) == len(ns)
assert {r for r,_ in pads} == set(ns)
assert all(b.FindFootprintByReference(f'D{i}').IsDNP() for i in range(6,15))
assert terminal('U14',19)=='USB_AWAKE'
assert terminal('U27',1)=='VBUS_DET'
assert terminal('U27',3)=='REQ_EN'
for name in ('USB_DP','USB_DM','/05 - USB-C/PORT_DP','/05 - USB-C/PORT_DM'):
 tracks = [t for t in b.GetTracks() if t.GetNetname()==name]
 vias = sum(isinstance(t,p.PCB_VIA) for t in tracks)
 length = sum(t.GetLength() for t in tracks if not isinstance(t,p.PCB_VIA))/1e6
 print(f'{name} total drawn segments {length:.2f} mm, vias {vias}')
assert all(t.GetLayer()==p.F_Cu for t in b.GetTracks() if t.GetNetname() in ('USB_DP','USB_DM'))
print("PASS complete pad inventory and LED DNP flags")
c4 = b.FindFootprintByReference("C4")
positive, negative = [c4.FindPadByNumber(i) for i in ("1","2")]
assert all((a.GetSize().x,a.GetSize().y)==(4000000,2000000) for a in (positive,negative))
assert negative.GetPosition().x-positive.GetPosition().x == 7100000
assert negative.GetNetname()=="GND" and positive.GetNetname()==terminal("R5",2)
print("PASS C4 standard F polarity, 4 x 2 mm lands, 3.1 mm gap")
