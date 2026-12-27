import json,re,sys,numpy as np
from pyproj import Transformer
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
B=json.load(open('/home/user/maps/make/box.json'));D=json.load(open('/home/user/maps/maps/data.json'))
def load(m):
    a,b,c,d,s=B[m];T=Transformer.from_crs(4326,s,always_xy=True);O=[]
    f=lambda g:[(lambda p:(p[0]-a,d-p[1]))(T.transform(q['lon'],q['lat'])) for q in g]
    for e in json.load(open(f'osm/{m}.json'))['elements']:
        t=e.get('tags',{})
        if 'building' in t:
            if e['type']=='way':G=[f(e['geometry'])]
            elif e['type']=='relation':G=[f(q['geometry']) for q in e['members'] if q.get('role')=='outer' and 'geometry' in q and len(q['geometry'])>3]
            else:continue
            for g in G:
                if len(g)>3:
                    P=Polygon(g).buffer(0)
                    if not P.is_empty:O.append((e['type'][0]+str(e['id']),t.get('name'),t,P))
    return O
def ln(m,k):
    L=[]
    for r in D[m][k]:
        for s in r[1].split('M'):
            q=[(float(x),float(y)) for x,y in re.findall(r'(-?[\d.]+) (-?[\d.]+)',s)]
            if len(q)>1:L.append(LineString(q))
    return unary_union(L)
if __name__=='__main__':
  for m in sys.argv[1:]:
    O=load(m);R=ln(m,'runs').union(ln(m,'lifts'));print('==',m,len(O),[b[:3] for b in D[m]['bases']])
    for r in (20,40,80):print(r,sum(P.distance(R)<r for *_,P in O))
    for i,n,t,P in O:
        if P.distance(R)<80:
            c=P.centroid;print(i,n or '-',t['building'],'%d,%d'%(c.x,c.y),'%dm2'%P.area,'d%d'%P.distance(R))
