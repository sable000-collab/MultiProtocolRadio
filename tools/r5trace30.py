"""Integrate one calibrated differential capture across R5, in seconds and volts."""
import argparse
import csv
import math

def integrate(data,r):
    if not math.isfinite(r) or r<=0:
        raise ValueError("Resistance must be positive and finite")
    start=last=None
    peak=energy=0.
    count=0
    for t,v in data:
        if not (math.isfinite(t) and math.isfinite(v)):
            raise ValueError("Nonfinite sample")
        if last is None:
            start=t
        else:
            dt=t-last
            if dt<=0:
                raise ValueError("Time must increase strictly")
            # Exact integral of the square of the linearly interpolated voltage.
            energy+=dt*(prev*prev+prev*v+v*v)/(3*r)
        peak=max(peak,abs(v))
        last,prev=t,v
        count+=1
    if count<2:
        raise ValueError("Need at least two samples")
    return count,last-start,peak,peak/r,peak**2/r,energy,energy/(last-start)

def test():
    for data,expected in [([(0,.22),(.001,.22)],.00022),
                          ([(0,-.22),(.001,.22)],.00022/3),
                          ([(0,0),(.0003,.22),(.001,0)],.00022/3)]:
        assert math.isclose(integrate(data,.22)[5],expected)
    for bad in [[],[(0,0)],[(0,0),(0,1)],[(0,0),(1,math.nan)]]:
        try:
            integrate(bad,.22)
        except ValueError:
            continue
        raise AssertionError("Bad input accepted")
    print("PASS synthetic traces and invalid inputs")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",nargs="?")
    parser.add_argument("--ohm",type=float,default=.22)
    parser.add_argument("--test",action="store_true")
    args=parser.parse_args()
    if args.test:
        if not __debug__:
            parser.error("Enable assertions")
        test()
    elif not args.file:
        parser.error("Supply CSV or --test")
    else:
        with open(args.file,encoding="utf-8-sig") as f:
            samples=((float(row["time_s"]),float(row["v_r5_V"])) for row in csv.DictReader(f))
            values=integrate(samples,args.ohm)
        print("Resistive estimate only. Includes baseline and noise.")
        for key,value in zip("samples duration_s peak_V peak_A peak_W energy_J mean_W".split(),values):
            print(key,format(value,".9g"))
