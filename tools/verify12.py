import pcbnew as p,csv,math,glob
b=p.LoadBoard(glob.glob('project/*pcb')[0]);ns={x:n for n,xs in list(csv.reader(open('project/Connections.csv',encoding='utf-8-sig')))[1:] for x in xs.split()}
pads=[]
for r,*_ in list(csv.reader(open('project/Placement12.csv')))[1:]:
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
 if d<.12:print(k,d,v.GetPosition())
