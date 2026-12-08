"""Reproduce the S-97 residential checks. Z3 lengths and areas are exact reals."""
from pathlib import Path
import subprocess
import re
import z3 as z

ROOT = Path(__file__).resolve().parent
log = []
def record(line):
    print(line)
    log.append(line)

def test(name, expected, *constraints, show=()):
    s = z.Solver()
    s.add(*constraints)
    got = s.check()
    if got != expected:
        raise AssertionError((name, expected, got, s.sexpr()))
    values = " ".join(f"{v}={s.model().eval(v)}" for v in show) if got == z.sat else ""
    record(f"PASS  {str(got):5}  {name}  {values}".rstrip())

def low(a,b):
    return z.If(a <= b, a, b)

def front(l,r,k,n):
    # §132(a),(d), ordinary two-neighbor branch. Table read in isolation.
    deep = z.And(4*k > 3*n, l >= 15, r >= 15)
    return deep, low(low(l,r),10), low(low(l,r),z.If(deep,15,10))

def sides(w):
    # §133(a) total only, given applicability.
    return z.If(w<28,0,z.If(w<31,w-25,z.If(w<40,6,z.If(w<50,8,10))))

def checks():
    record("Z3 "+z.get_version_string()+"  |  sat = witness, unsat = impossible under stated constraints")
    l,r,x,b,d,f = z.Reals("left right wall building depth front")
    k,n = z.Ints("qualifying total")
    deep,table,code = front(l,r,k,n)
    valid = z.And(l>=0,r>=0,n>=3,k>=0,k<=n,
                  k>=z.If(l>=15,1,0)+z.If(r>=15,1,0),
                  n-k>=z.If(l<15,1,0)+z.If(r<15,1,0))
    test("Can the ordinary two-neighbor minimum equal 12 ft?",z.unsat,valid,code==12)
    for count,required in [(8,10),(9,15)]:
        test(f"Colon scenario with {count}/11 qualifying gives {required} ft",z.unsat,
             valid,n==11,k==count,l>=15,r>=15,code!=required)
    test("Find a table-only passing wall",z.sat,valid,k==16,n==20,l==15,r==15,x>=table,x<code,show=(x,k,n))
    test("Counterexample to exact five-foot difference iff trigger",z.unsat,valid,
         code-table != z.If(deep,5,0))
    test("Any wall passing the section but failing the table?",z.unsat,valid,x>=code,x<table)
    test("Any decision switch outside the predicted interval or missing within it?",z.unsat,
         valid,z.Xor(z.And(x>=table,x<code),z.And(deep,x>=10,x<15)))
    test("A 15 ft wall clears both thresholds",z.sat,valid,k==16,n==20,l==15,r==18,x==15,x>=code,x>=table)
    for count,left,right,answer in [(15,15,15,10),(16,15,15,15),(16,14.99,15,10),(16,15,14.99,10),(16,7,18,7)]:
        test(f"Reject alternatives to {answer} ft for {count}/20 with neighbors {left},{right}",
             z.unsat,k==count,n==20,l==left,r==right,code!=answer)
    # §134(c)(1) rear yard plus street-facing wall. No projections.
    fits = z.And(x>=f,b>0,x+b+15<=d,10*(x+b)<=7*d)
    test("Positive room at or below front + 15?",z.unsat,f>=0,d<=f+15,fits)
    # Constructive converse for arbitrary reals: choose half the smaller slack.
    spare = low(d-f-15,7*d/10-f)
    test("Counterexample to constructed positive depth above boundary",z.unsat,
         f>=0,f<=15,d>f+15,x==f,b==spare/2,z.Not(fits))
    for floor,best in [(10,60),(15,55)]:
        test(f"100 ft lot with front {floor} attains {best}",z.sat,d==100,f==floor,b==best,fits)
        test(f"Any depth larger than {best}?",z.unsat,d==100,f==floor,b>best,fits)
    test("40 by 30, table-only five-foot strip",z.sat,d==30,f==10,b==5,fits)
    # Deletion test on the infeasible set, keeping coordinates nonnegative.
    # The 30% rear condition is weaker here. Keep it throughout.
    background = [x>=0,b>=0,10*(x+b)<=7*30]
    core = {"positive building": b>0, "front at least 15": x>=15, "rear at least 15": x+b<=15}
    test("40 by 30, all three conditions",z.unsat,*background,*core.values())
    for drop in core:
        test("Drop "+drop,z.sat,*background,*(v for k0,v in core.items() if k0!=drop),show=(x,b))
    w,a = z.Reals("width area")
    history = z.Bool("qualifying_history")
    numeric = z.And(w>=20,a>=1200,w>=16)  # full public frontage
    covered = z.Or(w>=33,z.And(history,z.Or(w<20,a<1200)))
    test("Strict scope gap differs from [20,33) among size-passing lots?",z.unsat,
         numeric,z.Xor(z.Not(covered),w<33))
    test("30 by 60 new lot outside strict scope but in numeric schedule",z.sat,
         numeric,w==30,a==1800,z.Not(history),z.Not(covered),sides(w)==5)
    for width,total in [(27.99,0),(28,3),(30,5),(31,6),(33,6),(40,8),(50,10)]:
        test(f"Reject alternative aggregate side yard at width {width}",z.unsat,w==width,sides(w)!=total)
    split = z.And(l>0,r>0,z.Or(l>=3,r>=3),l+r==w-25)
    test("28 ft, exactly the minimum split into two positive yards?",z.unsat,w==28,split)
    test("28 ft plus one inch, exact split works",z.sat,w==28+z.RealVal(1)/12,split,show=(l,r))
    test("28 ft, a larger total can fit two positive yards",z.sat,w==28,l==3,r==1,l+r>w-25)
    for threshold in (40,50):
        prior=w-z.RealVal(1)/12
        test(f"One-inch step at {threshold} loses exactly 23 inches",z.unsat,w==threshold,
             12*((prior-sides(prior))-(w-sides(w)))!=23)
    # §135(d)(1), Table 135A vs district summaries. Ordinary all-common case.
    # Distinct area pairs, excluding RH-1(S)'s special allocation.
    for zone,private,summary in [('RH-1(D) / RH-1',300,400),('RH-2',125,166),
        ('RH-3 / RM-1 / RTO-M',100,133),('RM-2 / RTO-1',80,106),
        ('RM-3 / RTO-C',60,80),('RM-4',36,48)]:
        gap=133*private-100*summary
        record(f"AREA  {zone}  §135 minus summary = {gap/100:+.2f} sq ft per unit before rounding")
        test(zone+" disagreement for two units, area only",z.sat if gap else z.unsat,
             a>=0,z.Xor(100*a>=2*133*private,a>=2*summary))
    test("RH-2 shared level garden 20 by 16.6, table passes and exact ratio fails",z.sat,
         a==20*z.RealVal("16.6"),a>=300,a>=2*166,100*a<2*125*133)
    # Net front yard, eligible unpaved planting also permeable. §132(g),(h).
    p,q,h = z.Reals("plants other_permeable impervious")
    surface = z.And(p>=0,q>=0,h>=0,p+q+h==250,5*p>=250,2*(p+q)>=250)
    test("Overlap allows 125 impervious",z.sat,surface,p==50,h==125,show=(p,q,h))
    test("More than 125 impervious?",z.unsat,surface,h>125)
    test("Turf pavers alone with no qualifying plants?",z.unsat,surface,p==0,q==250)

if __name__ == "__main__":
    checks()
    record(str(sum(line.startswith("PASS") for line in log))+" Z3 checks passed.")
    def run(*args):
        return subprocess.run(args,cwd=ROOT,text=True,stdout=subprocess.PIPE,check=True).stdout.strip()
    record(run("lean","--version"))
    proof=run("lean","-DwarningAsError=true","Zoning.lean")
    names=re.findall(r"^theorem (\w+)",(ROOT/"Zoning.lean").read_text(),re.M)
    if len(names)!=19 or any("'SF."+name+"'" not in proof for name in names):
        raise AssertionError("Missing theorem audit")
    for line in proof.splitlines():
        if "depends on axioms:" in line:
            axioms=set(line.split("[",1)[1].split("]")[0].split(", "))
            if axioms-{"propext","Classical.choice","Quot.sound"}:
                raise AssertionError(line)
        elif "does not depend on any axioms" not in line:
            raise AssertionError(line)
    record(proof)
    record(f"{len(names)} Lean theorems checked. No unfinished proofs or additional axioms.")
    (ROOT/"verification.txt").write_text("\n".join(log)+"\n")
