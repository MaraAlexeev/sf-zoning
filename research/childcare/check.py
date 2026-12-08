"""Independent checks for the two readings of Planning Code §414A.6(e)."""
import pathlib, re, subprocess
import z3 as z

root=pathlib.Path(__file__).resolve().parent
def lean(*args):
    return subprocess.check_output(['lean',*args],cwd=root,text=True).strip()
proof=lean('-DwarningAsError=true','Childcare.lean')
names=re.findall(r'^theorem (\w+)',(root/'Childcare.lean').read_text(),re.M)
seen=[]
for line in proof.splitlines():
    m=re.fullmatch(r"'Childcare\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[(.*)\])",line)
    if not m or set(filter(None,(m[2] or '').split(', ')))-{'propext','Classical.choice','Quot.sound'}:
        raise ValueError(line)
    seen.append(m[1])
if not names or sorted(seen)!=sorted(names):
    raise ValueError('Incomplete proof audit')
log=[lean('--version'),proof,'Z3 '+z.get_version_string()]
def test(label,expected,*rules):
    s=z.Solver()
    s.add(*rules)
    if s.check()!=expected:
        raise ValueError(label)
    log.append('PASS '+str(expected)+' '+label)
n=z.Int('legal_bedrooms')
test('Both literal counts, even ignoring the physical limit',z.unsat,n>=2,n==1)
test('General count alone, ignoring the physical limit',z.sat,n>=2)
test('One-bedroom condition alone on the tight site',z.sat,n==1,n<=1)
test('Read one as at least one, retain physical limit and general rule',z.unsat,n>=1,n<=1,n>=2)
test('One bedroom as an exception',z.sat,n==1,n<=1)
test('Two legal bedrooms when the condition does not trigger',z.sat,n==2,n>=2)
duty=z.Bool('required_to_leave_because_care_stopped')
test('Opposite move-out duties if both apply',z.unsat,duty,z.Not(duty))
test('Specific protection controls after 15 years',z.sat,z.Not(duty))
log.append(f'{len(names)} Lean proofs and {len(log)-3} Z3 checks passed.')
(root/'verification.txt').write_text('\n'.join(log)+'\n')
print(log[-1])
