"""Step 33. Quasi-static straight lines, micrometres. Run from repository root."""
import csv
import math
from itertools import product
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import cpwg
import usb_pair

if not __debug__:
    raise SystemExit("Assertions required")

@lru_cache(None)
def solve(pair,w,side,h,dk,t,d=4,extent=2400,full=False):
    # Symmetry plane is a magnetic wall for RF, electric wall for differential USB.
    # Side is the gap to the coplanar return. None removes only that return.
    start=(420-w)/2 if pair else 0
    end=start+(w if pair else w/2)
    edge=end+side if side is not None else math.inf
    def axis(points):
        # Resolve dielectric and metal corners. Stretch the two remote air boundaries.
        a=sorted(set(points))
        parts=[np.linspace(l,r,math.ceil((r-l)/d)+1) for l,r in zip(a,a[1:])]
        tail=a[-1]+np.geomspace(d+1,extent-a[-1],55)
        return np.unique(np.concatenate(parts+[tail]))
    x=axis([0,start,end,min(edge,end+200)]+([] if side is None else [edge,edge+50]))
    y=axis([-h,0,30.48,t,t+15.24,150])
    if full:
        # Explicit opposite potentials. Only the positive-x side has coplanar ground
        # in the one-sided case. Use the same mesh on both halves.
        assert pair
        x=np.r_[-x[:0:-1],x]
    X,Y=np.meshgrid(x,y)
    gx=np.abs(X) if full!="one" else X
    X=np.abs(X)
    sig=(X>=start)&(X<=end)&(Y>=0)&(Y<=t)
    fixed=sig|(Y==-h)|((gx>=edge)&(Y>=0)&(Y<=t))
    if pair and not full:
        fixed[:,0]=True
    free=~fixed.ravel()
    xm,ym=np.meshgrid((x[1:]+x[:-1])/2,(y[1:]+y[:-1])/2)
    gm=np.abs(xm) if full!="one" else xm
    xm=np.abs(xm)
    over=((xm>=start)&(xm<=end))|(gm>=edge)
    eps=np.where(ym<0,dk,np.where(ym<np.where(over,t+15.24,30.48),3.8,1)).ravel()
    n=X.size
    i=np.arange(n).reshape(X.shape)[:-1,:-1].ravel()
    j=i+len(x)
    left,right=np.r_[i,j,i,i+1],np.r_[i+1,j+1,j,j+1]
    ratio=(np.diff(y)[:,None]/np.diff(x)).ravel()
    def cap(er):
        weights=.5*np.r_[er*ratio,er*ratio,er/ratio,er/ratio]
        A=coo_matrix((np.r_[weights,weights,-weights,-weights],
                      (np.r_[left,right,left,right],np.r_[left,right,right,left])),
                     shape=(n,n)).tocsr()
        v=sig.ravel().astype(float)
        if full:
            v*=np.tile(np.sign(x),len(y))
        v[free]=spsolve(A[free][:,free],-(A@v)[free])
        return float(v@(A@v))*(.5 if full else 1 if pair else 2)
    return (2 if pair else 1)*376.7303137/math.sqrt(cap(eps)*cap(1))

rows=[]
for pair,tag,target,width,gap in [(False,"RF",50,150,200),(True,"USB",90,170,250)]:
    def case(name,dw=0,side=gap,h=99.4,dk=4.1,t=35,d=4,extent=2400):
        # Hold center pitch and original outer ground edge fixed as the conductor changes.
        s=None if side is None else side-dw/2
        z=solve(pair,width+dw,s,h,dk,t,d,extent)
        rows.append((tag,name,width+dw,420-width-dw if pair else "",s,h,dk,t,d,extent,
                     round(z,3),round(100*(z/target-1),2),"inside" if .9*target<=z<=1.1*target else "outside"))
        return z
    fine=case("nominal",d=2)
    mid=case("nominal",d=3)
    basic=case("nominal")
    remote=case("domain",extent=4800)
    old=usb_pair.solve(d=3) if pair else cpwg.solve(150,d=3)
    assert abs(old-mid)<.12 and abs(fine-mid)<.15 and abs(remote-basic)<.08
    print(tag,"nominal ohm at 4/3/2 um",*(round(x,3) for x in (basic,mid,fine)),
          "domain delta",round(remote-basic,4),"legacy delta at 3 um",round(mid-old,4))
    print("40.64 um Cu / 88.9 um PP / no side ground",
          *(round(x,2) for x in (case("alternate-Cu",t=40.64),
            case("legacy-PP",h=88.9),case("no-side",side=None))))
    if pair:
        both=solve(True,170,250,99.4,4.1,35,full="both")
        one=solve(True,170,250,99.4,4.1,35,full="one")
        assert abs(both-basic)<.001
        print("Full USB domain, both sides / one side, driven differential estimate",
              round(both,3),round(one,3))
    offset=-5 if pair else -3
    alt=case("candidate",dw=offset,d=2)
    altstudy=[case("candidate-study",dw=offset+delta,h=h,dk=dk,t=t)
              for delta,h,dk,t in product((-10,10),(94.43,104.37),(3.9,4.3),(35,40.64))]
    print("Candidate width, nominal and narrow range",width+offset,round(alt,2),
          round(min(altstudy),2),round(max(altstudy),2))
    for k in (.8,.9,1.1,1.2):
        case("width-only",dw=round(width*(k-1),4))
    for k in (.9,1.1):
        case("height-only",h=round(99.4*k,3))
    for k in (3.9,4.3):
        case("Dk-only",dk=k)
    for name,dw,hs in [("narrow-study",10,(94.43,104.37)),("wide-study",width*.2,(89.46,109.34))]:
        study=[case(name,dw=delta,h=h,dk=dk,t=t)
               for delta,h,dk,t in product((-dw,dw),hs,(3.9,4.3),(35,40.64))]
        print(name,"min/max",round(min(study),2),round(max(study),2),
              "outside target +/-10%",sum(not .9*target<=v<=1.1*target for v in study),"of",len(study))
with Path("checks/Impedance33.csv").open("w",newline="") as f:
    out=csv.writer(f,lineterminator="\n")
    out.writerow("Line,Scenario,Width_um,PairGap_um,SideGap_um,H_um,Dk,Cu_um,Mesh_um,Extent_um,Z_ohm,Deviation_pct,TenPct".split(","))
    out.writerows(rows)
print("Sensitivity only. No statistical yield estimate or production acceptance.")
