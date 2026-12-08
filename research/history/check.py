"""Independent consistency checks on the shipped annual series and source links."""
import csv, json, pathlib, urllib.parse
from html.parser import HTMLParser
from fractions import Fraction

root=pathlib.Path(__file__).resolve().parents[2]
site=root/'docs'
def csvrows(p):
    with p.open() as f:return list(csv.DictReader(f))
if not __debug__:raise RuntimeError('Run without Python optimization')
out={int(r['year']):r for r in csvrows(site/'history/housing.csv')}
assert list(out)==list(range(2006,2027))
assert len(csvrows(root/'research/history/acs-files.csv'))==57
assert [int(out[y]['homeless']) for y in out if out[y]['homeless']]==[5703,5823,5669,7008,6775,6858,8035,7754,8323,7973]
assert [y for y in out if not out[y]['rent']]==[2020,2026]
assert out[2020]['built']=='4996' and not out[2026]['built']
assert out[2025]['net']=='2669' and out[2025]['value']=='1316400'
assert out[2022]['age']=='82.43' and out[2023]['age']=='82.76'
for y,r in out.items():
    if r['total']:
        assert abs(float(r['occupancy'])-100*Fraction(int(r['occupied']),int(r['total'])))<=.005
        for k in ('value','rent'):
            assert int(r[k+'_real'])==round(Fraction(r[k])*Fraction(out[2025]['cpi'])/Fraction(r['cpi']))
    if r['age']:
        assert int(r['age_excluded'])>=int(r['age_outlier_units'])
        assert (r['age_raw']!=r['age'])==(y in (2022,2023))

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
        for attr in ('href','src'):
            if attr in a:self.links.append(a[attr])
pages={}
for p in site.rglob('*.html'):
    pages[p]=Links()
    pages[p].feed(p.read_text())
for p,page in pages.items():
    for href in page.links:
        u=urllib.parse.urlsplit(href)
        if u.scheme:continue
        dest=(p.parent/u.path).resolve() if u.path else p
        if dest.is_dir():dest=dest/'index.html'
        assert dest.is_file(),(p,href)
        if u.fragment:assert u.fragment in pages[dest].ids,(p,href)
print('Annual figures, missing years, outlier adjustments, local files and anchors passed.')
