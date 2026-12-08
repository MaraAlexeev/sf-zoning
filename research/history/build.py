"""Rebuild the downloadable series and static page from public aggregate inputs."""
from pathlib import Path
import csv, json, statistics, html, math
P=Path(__file__).resolve().parent
D=P.parents[1]/'docs'/'history'
def rows(f):
    with (P/(f+'.csv')).open() as src:return list(csv.DictReader(src))
years={y:dict(year=y) for y in range(2006,2027)}
for y in range(2006,2026):
    months=[float(r['index']) for r in rows('cpi') if int(r['month'][:4])==y and r['index']]
    assert len(months)==(11 if y==2025 else 12)
    years[y]['cpi']=round(statistics.mean(months),6)
for r in rows('acs'):
    y=int(r['year'])
    assert y!=2020 and int(r['total'])==int(r['occupied'])+int(r['vacant'])
    a=years[y]
    a.update({k:int(v) for k,v in r.items()})
    a['occupancy']=round(100*a['occupied']/a['total'],2)
    for k in ['value','rent','value_moe','rent_moe']:
        a[k+'_real']=round(a[k]*years[2025]['cpi']/a['cpi'])
for r in rows('builds'):
    a={k:int(v) for k,v in r.items()}
    assert a['built']-a['demolished']+a['alterations']==a['net']
    years[a['year']].update(a)
assert sum(r.get('built',0) for r in years.values())==51542
assert sum(r.get('net',0) for r in years.values())==56720
for r in rows('pit'):
    a={k:int(v) for k,v in r.items()}
    years[a['year']].update(a,homeless=a['sheltered']+a['unsheltered'])
# The grouped assessor totals include a single implausible 50,000-unit
# record in each of two rolls. Retain both means for comparison.
large=json.loads((P/'large-records.json').read_text())
excluded={(int(r['closed_roll_year']),int(r['year_property_built'])):int(float(r['number_of_units']))*int(r['count'])
          for r in large if float(r['number_of_units'])>=10000}
assert excluded=={(2022,1907):50000,(2023,1907):50000}
for y in range(2007,2026):
    stock=[(int(r['built'] or 0),int(r['units'])) for r in rows('assessor') if int(r['year'])==y]
    valid=[(b,n) for b,n in stock if 1800<=b<=y]
    raw=sum((y-b)*n for b,n in valid)/sum(n for b,n in valid)
    valid=[(b,n-excluded.get((y,b),0)) for b,n in valid]
    assert all(n>=0 for b,n in valid)
    used=sum(n for b,n in valid)
    years[y].update(age=round(sum((y-b)*n for b,n in valid)/used,2),age_units=used,age_raw=round(raw,2),age_outlier_units=excluded.get((y,1907),0),
                    age_excluded=sum(n for b,n in stock)-used)
assert years[2025]['age_units']==332427 and years[2025]['age']==83.84
assert years[2026]['homeless']==7973 and years[2024]['rent']==2448
assert [y for y,a in years.items() if 'value' not in a]==[2020,2026]
assert len([y for y,a in years.items() if 'homeless' in a])==10
with (D/'housing.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(dict.fromkeys(k for a in years.values() for k in a)),lineterminator='\n')
    w.writeheader()
    w.writerows(years.values())
events=json.loads((P/'laws.json').read_text())
assert len(set(e['id'] for e in events))==len(events)
assert [e['date'] for e in events]==sorted(e['date'] for e in events)
esc=html.escape
def story(e):
    links=' · '.join('<a href="'+esc(u)+'">'+esc(t)+'</a>' for t,u in e['sources'])
    return f"""<article id="{e['id']}" class="story">
    <p class="eyebrow">{esc(e['when'])} &nbsp; / &nbsp; {esc(e['kind'])}</p>
    <h2>{esc(e['title'])}</h2>
    <div class="sides"><div><h3>Before</h3><p>{esc(e['before'])}</p></div>
    <div><h3>What followed</h3><p>{esc(e['after'])}</p></div></div>
    <p class="limit">{esc(e['note'])}</p><p class="sources">{links}</p><a class="switch" href="#choose">Choose another date ↑</a></article>"""
opts=''.join(f'<option value="{e["id"]}"'+(' selected' if e['id']=='fourplex' else '')+f'>{e["date"][:4]} · {esc(e["label"])}</option>' for e in events)
def num(a,k):
    if k not in a:return '—'
    v=a[k]
    if k in ('value','rent'):return f'${v:,}'
    if k=='occupancy':return f'{v:.1f}%'
    if k=='age':return f'{v:.1f}'
    return f'{v:,}'
table=''.join('<tr><th scope="row">'+str(y)+'</th>'+''.join('<td>'+num(a,k)+'</td>' for k in ['value','rent','occupancy','built','age','homeless'])+'</tr>' for y,a in years.items())
s=(P/'template.html').read_text()
for k,v in dict(STORIES='\n'.join(map(story,events)),OPTIONS=opts,TABLE=table,DATA=json.dumps(dict(years=list(years.values()),events=[{k:e[k] for k in ('id','label','date')} for e in events]),separators=(',',':'))).items():
    s=s.replace('@@'+k+'@@',v)
assert '@@' not in s
(D/'index.html').write_text(s)
print(len(events),'policy dates and',len(years),'calendar years checked')
