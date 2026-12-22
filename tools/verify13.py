import pcbnew as p,csv,math,glob
b=p.LoadBoard(glob.glob('project/*pcb')[0]);ns={x:n for n,xs in list(csv.reader(open('project/Connections.csv',encoding='utf-8-sig')))[1:] for x in xs.split()}
pads=[]
for r,*_ in list(csv.reader(open('project/Placement13.csv')))[1:]:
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
