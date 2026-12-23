"""A03 quote only. Run in a disposable clean checkout with KiCad 10.0.8."""
from pathlib import Path
import csv, re, shutil, subprocess, zipfile
from collections import Counter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

if not __debug__:
    raise SystemExit('Assertions required')
pcb = 'project/SABLE-A03-09.kicad_pcb'
out = Path('build/quote37')
out.mkdir(parents=True, exist_ok=True)
plots = out / 'plots'
plots.mkdir(exist_ok=True)
stem = 'TriLink-A03'
def run(*args):
    subprocess.run(args, check=True)

layers = ['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu','F.Mask','B.Mask','F.Silkscreen','Edge.Cuts']
run('kicad-cli','pcb','drc','--schematic-parity','--refill-zones','--exit-code-violations','-o',out/'DRC.txt',pcb)
run('kicad-cli','pcb','export','gerbers','--no-protel-ext','-l',','.join(layers),'-o',str(plots)+'/',pcb)
run('kicad-cli','pcb','export','drill','--excellon-separate-th','-o',str(plots)+'/',pcb)
run('/usr/bin/python3','tools/assembly23.py')
run('/usr/bin/python3','tools/stencil31.py','build/assembly23')
run('/usr/bin/python3','tools/endpoints34.py')
def read(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def one(folder, suffix):
    path, = Path(folder).glob('*-'+suffix)
    return path
files = {}
for idx, name in enumerate(['F_Cu','GND2','UART','GND4','PWR','B_Cu','F_Mask','B_Mask','F_Silkscreen','Edge_Cuts']):
    p = one(plots,name+'.gbr')
    txt = p.read_text()
    if idx < 6:
        assert f'FileFunction,Copper,L{idx+1},' in txt
    if name in ('F_Cu','F_Mask'):
        def geometry(s):
            return [line for line in s.splitlines() if not line.startswith(('%TF.','G04'))]
        assert geometry(txt) == geometry(one('build/assembly23',name+'.gbr').read_text())
    if name=='Edge_Cuts':
        xy = Counter(re.findall(r'^X(-?\d+)Y(-?\d+)',txt,re.M))
        assert len(xy)==8 and set(xy.values())=={2}
        xs,ys=zip(*[(int(x),int(y)) for x,y in xy])
        assert (min(xs),max(xs),min(ys),max(ys))==(24000000,396000000,-174000000,-100000000)
    files[stem+'-'+layers[idx].replace('.','_')+'.gbr']=p
files[stem+'-F_Paste.gbr']=one('build/assembly23','F_Paste.gbr')
for kind,count in [('PTH',710),('NPTH',10)]:
    p=one(plots,kind+'.drl')
    data=p.read_text()
    hits=re.findall(r'^X.*',data,re.M)
    assert len(hits)==count and data.count('G85')==(4 if kind=='PTH' else 0)
    if kind=='PTH':
        tools={}
        vias=Counter()
        for line in data.splitlines():
            if re.fullmatch(r'T\d+C[.\d]+',line):
                n,d=line.split('C')
                tools[n]=float(d)
            elif line in tools:
                diameter=tools[line]
            elif line.startswith('X') and diameter<=.3:
                x,y=map(float,line[1:].split('Y'))
                vias[round(x*1000)-24000,round(y*1000)+174000,diameter]+=1
        assert sum(vias.values())==657
        # Excellon reports 1 um increments. Match each axis within half a unit.
        for row in read('build/review34/Vias.csv'):
            x,y,d=(float(row[k]) for k in ('X','Y','Drill'))
            match, = [v for v in vias if v[2]==d and abs(v[0]-x*1000)<=.500001
                      and abs(v[1]-y*1000)<=.500001]
            assert vias.pop(match)==1
        assert not vias
    files[stem+'-'+kind+'.drl']=p
bom=read('assembly/BOM23-review.csv')
cpl=read('assembly/CPL23-review.csv')
refs=Counter(r for group in bom for r in group['Designator'].split(','))
assert len(bom)==62 and len(cpl)==len(refs)==212 and refs==Counter(r['Designator'] for r in cpl)
assert all(r['Layer']=='Top' and 24<=float(r['Mid X'])<=396 and -174<=float(r['Mid Y'])<=-100 for r in cpl)
with (out/(stem+'-BOM.csv')).open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Comment','Designator','Footprint','Manufacturer','Manufacturer Part Number'])
    for r in bom:
        mpn=r['Manufacturer Part Number']
        assert mpn and len(r['Designator'].split(','))==int(r['Quantity'])
        w.writerow([mpn,r['Designator'],r['Footprint'],r['Manufacturer'],mpn])
shutil.copyfile('assembly/CPL23-review.csv',out/(stem+'-CPL.csv'))

# Mark straight-section examples on the finished board and list absolute Gerber coordinates.
segments=read('build/review34/Segments.csv')
sites=[('A','U19 - J5','/08 - Thread/RF_50R',21,63),('B','U23 - R103','/09 - ZWave/RFIO',186,58.5),
       ('C','R103 - J6','Net-(J6-In)',186,63),('D','U15 - J4','/07 - Zigbee/RF_50R',351,63),
       ('E','J2 - U13','/05 - USB-C/PORT_DP',15,15.96),('F','U13 - U14','USB_DP',25,15.96)]
def covers(net,x,y,width):
    return any(r['Net']==net and r['Layer']=='F.Cu' and float(r['Width'])==width and
               min(float(r['X1']),float(r['X2']))<=x<=max(float(r['X1']),float(r['X2'])) and
               min(float(r['Y1']),float(r['Y2']))<=y<=max(float(r['Y1']),float(r['Y2'])) and
               (r['X1']==r['X2'] or r['Y1']==r['Y2']) for r in segments)
c=Canvas(str(out/'locations.pdf'),pagesize=(960,640))
def label(x,y,s,size=12,bold=False,color='#152943'):
    c.setFillColor(HexColor(color))
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    c.drawString(x,y,s)
label(34,600,'SABLE TriLink A03    /    Impedance control',23,True)
label(34,573,'JLC06161H-3313    |    Six layers    |    L1 top signals over L2 solid GND    |    Units mm    |    Quote only',13)
c.setFillColor(HexColor('#E6F1F3'))
c.roundRect(34,364,892.8,177.6,5,stroke=0,fill=1)
label(320,447,'TOP VIEW    /    372 x 74    /    USB-C at left',15,True)
for col,title in zip([34,68,204,344,438,510,600,715],['ID','Route','Target','Width','Pair gap','Side GND','Board X / Y','Gerber X / Y']):
    label(col,329,title,12,True)
for i,(key,route,net,x,y) in enumerate(sites):
    usb=i>=4
    assert covers(net,x,y,.17 if usb else .15)
    if usb:
        assert covers(net[:-1]+'M',x,15.54,.17)
        y=15.75
    a,b=34+x*2.4,364+y*2.4
    col='#964000' if usb else '#006556'
    c.setFillColor(HexColor(col))
    c.circle(a,b,4,stroke=0,fill=1)
    label(a-4,b+(10 if key not in 'BE' else -18),key,13,True,col)
    for left,val in zip([34,68,204,344,438,510,600,715],[key,route,'90 ohm diff' if usb else '50 ohm SE',
            '0.170' if usb else '0.150','0.250' if usb else '--','0.250' if usb else '0.200',
            f'{x} / {y}',f'{x+24} / {y-174}']):
        label(left,301-i*25,val,12,False,col)
label(34,134,'RF tolerance +/-5 ohm. USB tolerance +/-9 ohm. Pair gap is edge to edge. USB locations indicate pair centers.',12,True)
label(34,107,'Board origin is lower left, Y up. Gerber origin is shared by the CPL and drills. Points locate representative straight runs.',12)
label(34,83,'Side GND is nominal where present. Check USB with and without side copper. Leave pad escapes and the L3 crossover intact.',12)
label(34,59,'Return pressed stack, etched geometry and impedance estimates. Submit any changes for approval. Do not alter RF launches.',12)
label(34,35,'No production release. Do not extend these short nets to make test coupons.',12,True)
c.save()
run('pdftoppm','-singlefile','-jpeg','-r','160','-jpegopt','quality=96',out/'locations.pdf',out/'Impedance')
files['Impedance.jpg']=out/'Impedance.jpg'
archive=out/(stem+'-Gerber.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for name,path in files.items():
        z.write(path,name)
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==14 and z.testzip() is None
print('PASS six copper layers, masks, front legend, outline, filtered paste, PTH/NPTH, impedance JPG')
print('PASS 657 vias, 710 plated hits including 4 slots, 10 NPTH, 62 BOM groups, 212 top placements')
