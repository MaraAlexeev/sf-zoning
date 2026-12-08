"""Recalculate the parcel screens. Run with Python 3, Shapely 2 and pyproj.
Without an argument fetch the study queries. Alternatively pass a directory
of cached JSON responses named after the first column of queries.txt.
Outputs go into the working directory. Live data may change or require
additional pages. Confirm active row counts if repeating on a later date.
"""
import csv,json,math,sys,urllib.request
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
Q=dict(line.split() for line in Path(__file__).with_name('queries.txt').read_text().splitlines())
def read(key):
    if len(sys.argv)>1:
        return json.loads((Path(sys.argv[1])/(key+'.json')).read_text())
    with urllib.request.urlopen(Q[key],timeout=180) as r: return json.load(r)
def save(name,rows):
    with open(name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
proj=Transformer.from_crs(4326,2227,always_xy=True).transform
def geom(g):return transform(proj,shape(g))
def address(r):return ' '.join(r.get(k,'') for k in ['from_address_num','street_name','street_type']).strip()
def main():
    ids={r['blklot'] for r in read('changesgroup')}
    seen=set()
    leads=[]
    total=0
    for key in Q:
        if not key.startswith('det'):continue
        for r in read(key):
            id=r['blklot']
            if id in seen:raise ValueError('Repeated parcel '+id)
            seen.add(id)
            p=geom(r['shape'])
            box=p.minimum_rotated_rectangle
            a=list(box.exterior.coords)
            w,d=sorted(round(math.dist(a[i],a[i+1]),3) for i in range(2))
            area=round(p.area,2)
            fill=round(p.area/box.area,5)
            if not (20<=w<33 and area>=1200 and fill>=.99):continue
            total+=1
            if w>=28:leads.append(dict(parcel=r['block_num']+'/'+r['lot_num'],address=address(r),short_ft=w,long_ft=d,area_sqft=area,fill=fill,change_log_match=id in ids,parcel_url='https://sfplanninggis.org/pim?search='+id))
    save('Narrow-lots.csv',sorted(leads,key=lambda r:r['address']))
    print(len(seen),'active RH-1(D),',total,'20 to under 33,',len(leads),'28 to under 33')
    print(len(ids & seen),'changed IDs across district,',sum(r['change_log_match'] for r in leads),'among leads')
    lines={r['id']:geom(r['geometry']).buffer(0) for k in Q if k.startswith('setbacks') for r in read(k)['features']}
    sg=list(lines.values())
    tree=STRtree(sg)
    def overlap(p):return max([p.intersection(sg[i]).area for i in tree.query(p)]+[0])
    print(len(sg),'setback polygons. Largest overlap in sq ft at 875 Francisco',overlap(geom(next(r['shape'] for r in read('block0048') if r['lot_num']=='011A'))))
    block=read('block3109')
    ps=[geom(r['shape']).buffer(0) for r in block]
    fs=[geom(r['shape']).buffer(0) for r in read('foot3109')]
    boundary=unary_union([p.buffer(.12) for p in ps]).buffer(-.12).boundary
    result=[]
    for r,p in zip(block,ps):
        if r['street_name']!='COLON':continue
        edge=p.boundary.intersection(boundary.buffer(.3))
        parts=[f.intersection(p) for f in fs]
        gap=min(t.distance(edge) for t in parts if t.area>1)
        result.append(dict(parcel='3109/'+r['lot_num'],address=address(r),map_gap_ft=round(gap,1),largest_overlay_sqft=round(overlap(p),3),interior_pair='003'<=r['lot_num']<='009'))
    save('Colon.csv',sorted(result,key=lambda r:r['parcel']))
    print(len(result),'Colon lots,',sum(r['map_gap_ft']>=15 for r in result),'mapped gaps at least 15 ft')
if __name__=='__main__':main()
