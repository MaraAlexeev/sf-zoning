"""Re-run all formal checks with Python 3, Lean and z3-solver."""
import itertools,math,re,subprocess
from pathlib import Path
import z3 as z
if not __debug__:
    raise RuntimeError('Run without Python optimization so enumeration assertions are checked.')
here=Path(__file__).resolve().parent
lines=[]
def log(s):
    print(s)
    lines.append(s)
def check(label,expected,*rules):
    s=z.Solver()
    s.add(*rules)
    result=s.check()
    if result!=expected:raise RuntimeError((label,result,s))
    log(f'PASS {str(result):5}  {label}')
def minimal(label,background,clauses):
    check(label,z.unsat,*background,*clauses.values())
    for k in clauses:
        check(label+' without '+k,z.sat,*background,*(v for key,v in clauses.items() if key!=k))

log('Z3 '+z.get_version_string()+'. SAT means these selected conditions admit a solution.')
n=z.Int('units')
corner=z.Bool('corner')
rear=[z.Bool('rear'+str(i)) for i in range(1,5)]
must=z.Implies(n==4,rear[-1])
ban=z.Implies(corner,z.Not(z.Or(rear)))
minimal('Four new homes on one corner lot',[n==4,corner],{'(i)':must,'(ii)':ban})
check('Only the four-unit corner combination is impossible for these clauses',z.unsat,
      z.Xor(z.Exists(rear,z.And(must,ban)),z.Not(z.And(n==4,corner))))
check('Express exemption for corners from (i)',z.sat,n==4,corner,z.Implies(z.Not(corner),must),ban)
layouts=list(itertools.product([False,True],repeat=4))
assert len(layouts)==16 and not any(t[-1] and not any(t) for t in layouts)
log('Direct enumeration of four location flags: 16 patterns, 0 pass both.')

# Five floors, 20 homes each. Keep floor tenure fixed until the repair test.
a=[z.Int('affordable'+str(i)) for i in range(5)]
r=[20,20,20,0,0]
bg=[sum(a)==5]+[z.And(x>=0,x<=20) for x in a]
minimal('100 homes, majority rental, two owner-only floors',bg,{
 'all affordable must be rentals':z.And(*[x<=y for x,y in zip(a,r)]),
 'proportional floors':z.And(*[100*x==5*20 for x in a])})
check('Exchange two rental and two ownership locations',z.sat,*bg,
      *[x==1 for x in a],*[x<=y for x,y in zip(a,[19,19,20,1,1])])
# Floor 1 has a+b units selected, two-bedroom units a+c,
# one-bathroom units a+d. The other labels are complements.
w,x,y,t=z.Ints('a b c d')
v=[w,x,y,t]
minimal('40 apartments, three exact margins',[sum(v)==2]+[z.And(i>=0,i<=10) for i in v],
        {'floor':w+x==1,'bedroom':w+y==1,'bathroom':w+t==1})
units=[kind for kind in [(1,2,1),(1,3,2),(2,2,2),(2,3,1)] for _ in range(10)]
pairs=list(itertools.combinations(units,2))
assert len(pairs)==780 and all(any(i==j for i,j in zip(u,v)) for u,v in pairs)
log('Direct enumeration: all 780 unordered apartment pairs fail at least one exact split.')
u,v=z.Ints('homes rooms')
minimal('Group housing on an empty site under cumulative reading',[v>0],
        {'dwelling increase':u>0,'no mixing':z.Not(z.And(u>0,v>0))})
# Exact distribution is possible on each floor iff its size is divisible
# by the reduced denominator. Check all proper two-floor splits to 500.
count=0
for total in range(25,501):
    affordable=(5*total+50)//100
    step=total//math.gcd(total,affordable)
    for floor in range(1,total):
        assert ((floor*affordable)%total==0)==(floor%step==0)
        if total<=29:assert floor%step!=0
        count+=1
log(f'Checked the divisibility test on {count:,} two-floor splits, 25–500 homes.')
log(subprocess.check_output(['lean','--version'],cwd=here,text=True).strip())
src=(here/'Conflicts.lean').read_text()
proof=subprocess.run(['lean','-DwarningAsError=true','Conflicts.lean'],cwd=here,text=True,capture_output=True)
if proof.returncode:raise RuntimeError(proof.stdout+proof.stderr)
names=re.findall(r'^theorem (\w+)',src,re.M)
seen=[]
for line in proof.stdout.splitlines():
    m=re.fullmatch(r"'SFStudy\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])",line)
    if not m:raise RuntimeError(line)
    if m[2] and set(m[2].split(', '))-{'propext','Classical.choice','Quot.sound'}:raise RuntimeError(line)
    seen.append(m[1])
    log(line)
if sorted(seen)!=sorted(names) or not names:raise RuntimeError('Missing axiom audit')
log(f'{len(names)} Lean theorems and {sum(s.startswith("PASS ") for s in lines)} Z3 checks passed.')
(here/'verification.txt').write_text('\n'.join(lines)+'\n')
