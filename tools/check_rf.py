"""Run /usr/bin/python3 check_rf.py raw.xml project_directory with KiCad 10 pcbnew."""
import csv,sys,os,math,itertools,xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew as k
if not __debug__:raise SystemExit('Assertions required')
doc=ET.parse(sys.argv[1]);d=Path(sys.argv[2]).resolve()
def read(n):return list(csv.reader((d/n).open(encoding='utf-8-sig')))
nets={};pin={};func={}
for n in doc.findall('.//net'):
 key=n.get('name');nets[key]=set()
 for node in n:
  p=node.get('ref')+'.'+node.get('pin')
  assert p not in pin,p
  nets[key].add(p);pin[p]=key;func[p]=node.get('pinfunction','').split('_')[0]
assert nets=={a:set(b.split()) for a,b in read('Connections.csv')[1:]}
parts={c.get('ref'):c for c in doc.findall('.//comp')}
bom=read('BOM.csv')[1:]
assert len(bom)==len(parts)
for ref,val,fp,spec,status in bom:
 comp=parts[ref]
 assert val==comp.findtext('value') and fp==comp.findtext('footprint')
 assert (status=='DNP')==(comp.find("property[@name='dnp']")!=None)
print('Fresh XML vs CSV PASS',len(nets),'nets',len(parts),'references')
def same(*pins):
 assert len(set(pin[x] for x in pins))==1,pins
def exact(*pins):assert nets[pin[pins[0]]]==set(pins),pins
def serial(*args):
 for a,b in zip(args,args[1:]):
  p=a if '.' in a else a+'.2';q=b if '.' in b else b+'.1'
  same(p,q)
 for r in args[1:-1]:
  assert parts[r].find("property[@name='dnp']")==None
  assert parts[r].findtext('value') in ('0','33')
mg='GND PB04 PB03 PB02 PB01 PB00 PA00 PA01 PA02 PA03 PA04 PA05 PA06 GND VDD PA07 PA08 PD03 PD02 PD01 PD00 PC00 GND PC01 PC02 PC03 PC04 PC05 PC06 PC07 RESETn GND RFOUT GND GND GND'.split()
zw='RESETn GND RFIO GND PB06 PB05 PB04 PB03 PB02 PB01 PB00 PA00 PA01 PA02 PA03 PA04 PA05 DECOUPLE PA06 PA07 PA08 PA09 PA10 VDCDC VREGVDD IOVDD GND PD05 PD04 PD03 PD02 PD01 PD00 PC00 PC01 PC02 PC03 PC04 PC05 PC06 PC07 PC08 PC09 GND GND GND GND GND'.split()
def loadfp(ref):
 lib,fp=parts[ref].findtext('footprint').split(':')
 root=d if lib=='SABLE' else Path('/usr/share/kicad/footprints')
 return k.FootprintLoad(str(root/(lib+'.pretty')),fp)
for i,design in enumerate(['ZB','THR','ZW']):
 ref=['U15','U19','U23'][i];m=ref+'.';h=['U16.','U20.','U24.'][i];j=['J4','J5','J6'][i]
 labels=mg if i<2 else zw
 for n,label in enumerate(labels,1):
  x=m+str(n);assert func[x]==label,(x,func[x],label)
  if label=='GND':assert pin[x]=='GND'
  if label in ['VDD','VREGVDD','IOVDD']:assert pin[x]=='3V3_'+design
  if label in ['DECOUPLE','VDCDC']:exact(x)
 assert pin[h+'14']=='3V3_'+design and pin[h+'1']==pin[h+'8']=='3V3_DIG'
 same(h+'7',j+'.2','U14.25')
 reset=['U11.4','U9.4','U10.4'][i]
 exact(m+('31' if i<2 else '1'),reset,['U17.4','U21.4','U25.4'][i],['TP25.1','TP23.1','TP24.1'][i],f'J{7+i}.5')
 for offset,gate in enumerate(('U27','U28')):
  raw = f"U14.{[38,32,28][i]-offset}"
  request = f"U{17+4*i+offset}.2"
  bias = 57+2*i+offset
  exact(raw, f"R{bias}.2", gate+'.'+str([5,9,12][i]))
  exact(request, f"R{bias+49}.2", gate+'.'+str([6,8,11][i]))
  for r in [bias, bias+49]:
   assert pin[f'R{r}.1']=='3V3_DIG' and parts[f'R{r}'].findtext('value')=='10k'
 same(m+('22' if i<2 else '10'),['U18.4','U22.4','U26.4'][i])
 header = f'J{7+i}'
 assert parts[header].findtext('footprint') == 'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical'
 assert pin[header+'.1']=='3V3_'+design and pin[header+'.2']=='GND'
 for index,terminal in enumerate((3,4,6)):
  node=m+str((8 if i<2 else 13)+index)
  exact(node, header+'.'+str(terminal))
  assert pin[node].endswith('/'+('SWCLK','SWDIO','SWO')[index])
 print(header,design,'VTref GND SWCLK SWDIO RESETn SWO PASS')
 for a,b in zip(['2','3'],[0,2]):serial('U14.'+str([57,49,16][i]-b),'R'+str(42+3*i+b//2),h+a)
 for a,b in zip(['4','5'],[1,3]):serial(h+a,'R'+str([84,93,98][i]+(b-1)//2),'U14.'+str([57,49,16][i]-b))
 if i<2:
  exact(m+'33',j+'.1');serial(h+'13','R'+str(80+i*9),m+'13');serial(h+'11','R'+str(81+i*9),m+'12')
  for r in [82+i*9,83+i*9]:assert parts['R'+str(r)].find("property[@name='dnp']")!=None
  same(h+'12',m+'17');same(h+'10',m+'16')
 else:
  exact(m+'3','R103.1','C63.1');exact('R103.2',j+'.1','C64.1');serial(m+'3','R103',j+'.1')
  for r in ['C63','C64']:assert parts[r].find("property[@name='dnp']")!=None
  for a,b in zip([13,12,11,10],[22,23,21,12]):same(h+str(a),m+str(b))
 f=loadfp(ref);pads=[p for p in f.Pads() if p.GetNumber()]
 assert sorted(int(p.GetNumber()) for p in pads)==list(range(1,len(labels)+1))
 gap=min(math.hypot(max(0,abs(a.GetPosition().x-b.GetPosition().x)-(a.GetBoundingBox().GetWidth()+b.GetBoundingBox().GetWidth())/2),max(0,abs(a.GetPosition().y-b.GetPosition().y)-(a.GetBoundingBox().GetHeight()+b.GetBoundingBox().GetHeight())/2))/1e6 for a,b in itertools.combinations(pads,2))
 assert gap>.1
 fj=loadfp(j);assert sorted(p.GetNumber() for p in fj.Pads() if p.GetNumber())==['1','2','2']
 print(ref,design,len(labels),'pins PASS, nominal bounding-box gap mm',round(gap,3),j,'pads 1,2,2 PASS')
exact('D5.1','R39.1','J2.A4','J2.A9','J2.B4','J2.B9')
print('PASS connections, BOM, DNP, RF / reset / UART / SWD and footprint pad inventory. No physical or RF measurements.')

exact('U14.19','R104.1','U27.2')
exact('U12.4','TP26.1','R41.1','U14.61','U13.1','U27.1')
exact('U27.3','R105.1',*[f'{u}.{p}' for u in ('U27','U28') for p in (4,10,13)])
exact('D5.1','R39.1','J2.A4','J2.A9','J2.B4','J2.B9')
exact('R39.2','R40.1','U12.2')
exact('U28.3')
same('U28.1','U28.2','U14.59')
for r in ('R41','R104','R105'):
 assert pin[r+'.2']=='GND' and parts[r].findtext('value')=='10k'
for u in ('U27','U28'):
 assert parts[u].findtext('value')=='SN74LVC126APWR'
 assert pin[u+'.7']=='GND' and pin[u+'.14']=='3V3_DIG'
for i in range(3):
 exact(f'R{44+i*3}.2',f'TP{29+i*3}.1')
print('PASS VBUS detection, U14.19, enable bias, six independent gates, DTR test pads')
