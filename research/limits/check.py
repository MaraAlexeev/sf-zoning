"""Run with Python 3, z3-solver and Lean. No network or parcel API needed."""
from pathlib import Path
import csv, json, math, re, subprocess
from fractions import Fraction
import z3 as z

if not __debug__:
    raise RuntimeError('Run without -O so all checks are enabled')
here = Path(__file__).resolve().parent
read = lambda f: json.loads((here/f).read_text())
log = []
def run(*args):
    p = subprocess.run(args, cwd=here, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stdout+p.stderr)
    return p.stdout.strip()
log.append(run('lean','--version'))
proof = run('lean','-DwarningAsError=true','Further.lean')
names = re.findall(r'^theorem (\w+)',(here/'Further.lean').read_text(),re.M)
seen = []
for line in proof.splitlines():
    m = re.fullmatch(r"'Further\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])",line)
    assert m and set(filter(None,(m[2] or '').split(', '))) <= {'propext','Classical.choice','Quot.sound'},line
    seen.append(m[1])
assert sorted(names)==sorted(seen) and names
log.extend([proof,'Z3 '+z.get_version_string()+'. SAT means only these tests can be met.'])
def test(label, expected, *rules):
    s=z.Solver()
    s.add(*rules)
    got=s.check()
    assert got==expected,(label,got)
    log.append('PASS '+str(got)+' '+label)
def pair(label,base,a,b):
    test(label,z.unsat,*base,a,b)
    test(label+' without first rule',z.sat,*base,b)
    test(label+' without second rule',z.sat,*base,a)

# Area variables range over all real numbers. No rounding to whole feet.
u,g=z.Reals('comparable gross')
for label,old,cap in [('Central',4000,3000),('All SRO',400,350)]:
    pair(label,[u>=0,g>=0,u<=g],10*u>=9*old,g<=cap)
test('Central exact boundary',z.sat,10*u>=9*z.RealVal('10000/3'),u<=g,g<=3000)
test('Central above exact boundary',z.unsat,10*u>9*z.RealVal('10000/3'),u<=g,g<=3000)
# Try all placements of the two required units in four distinct slots.
sizes=[z.Real('g'+str(i)) for i in range(4)]
cap=z.Sum([z.If(x>4000,1,0) for x in sizes])<=1
def replace(a,b):
    return z.Or(*[z.And(10*x>=9*a,10*y>=9*b)
                  for i,x in enumerate(sizes) for j,y in enumerate(sizes) if i!=j])
pair('Two large replacements', [x>0 for x in sizes],replace(5000,5000),cap)
test('One smaller original',z.sat,*[x>0 for x in sizes],replace(5000,4000),cap)
n,e,a=z.Ints('ordinary extra area')
floor=lambda a:(50*a+21780)/43560 if z.is_expr(a) else (50*a+21780)//43560
pair('33 Marcela',[n>=2],n>=floor(5235),n<=4)
for extra in (1,2):
    test(str(extra)+' extra counted toward minimum only',z.sat if extra==2 else z.unsat,
         n>=2,n<=4,n+extra>=floor(5235))
test('Any whole lot area violating the threshold formula',z.unsat,a>=0,(floor(a)>4)!=(a>=3921))
# §102 corner status is read manually from Assessor Block Book 2856.
# Leave all three street junctions out even if a particular angle exceeds 135°.
omit={'2856001','2856009','2856014'}
areas={x['parcel_number']:Fraction(x['lot_area']) for x in read('roll.json')}
assert all(x['closed_roll_year']=='2025' for x in read('roll.json'))
district='Family and Senior Housing Opportunity SUD'
assert district in [x['attributes']['name'] for x in read('within.json')['features']]
layers={x['layerId']:x['value'] for x in read('marcela.json')['results']}
assert layers[4]==district and layers[23]=='2856015' and 'R-4' in layers[5]
# Great-circle distance to SFMTA stop 15730. Screen only, no legal boundary determination.
def distance(lat,lon):
    p,q=map(math.radians,(lat,37.748351))
    h=math.sin((p-q)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(lon+122.458623)/2)**2
    return 2*3958.76*math.asin(math.sqrt(h))
rows=[]
for x in read('parcels.json'):
    id=x['blklot']
    if id in omit: continue
    lat,lon=float(x['centroid_latitude']),float(x['centroid_longitude'])
    assert -122.46095<lon<-122.4598 and 37.7478<lat<37.7491
    d=distance(lat,lon)
    assert d<.15 and x['zoning_code']=='RH-1(D)' and areas[id].denominator==1
    area=int(areas[id])
    target=math.floor(Fraction(50*area,43560)+Fraction(1,2))
    assert target==floor(area)
    choices=[k for k in (2,3,4) if k>=target]
    addr=str(x['from_address_num'])+' '+x['street_name'].title()+' '+x['street_type'].title()
    rows.append([id,addr,area,round(d,3),target,4,' '.join(map(str,choices)) or 'none'])
assert len(rows)==13 and {r[0] for r in rows if r[-1]=='none'}=={'2856008','2856011','2856015','2856021'}
with (here/'block2856.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(['parcel','address','sq_ft','miles_to_stop_approx','tier_3_min','program_max','counts_passing_both_no_ADU'])
    w.writerows(rows)
log.extend(['13 interior lots screened. Four fail both bounds taken together.',
            'Only lot geometry, district and numerical tests were screened. See Report.html.',
            f'{len(names)} Lean proofs and {sum(x.startswith("PASS ") for x in log)} Z3 checks passed.'])
(here/'verification.txt').write_text('\n'.join(log)+'\n')
print(log[-1])
