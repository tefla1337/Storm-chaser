import json,glob
from geo import *
from pyproj import Transformer
BX=json.load(open(__import__('os').path.abspath(__file__+'/../../..')+'/make/box.json'))
def osm(m):
    try:J=json.load(open(f'osm-{m}.json'))['elements']
    except Exception:return [],np.zeros((0,2)),{}
    a,b,c,d,s=BX[m];T=Transformer.from_crs(4326,s,always_xy=True);xy=lambda o,l:(lambda p:(p[0]-a,d-p[1]))(T.transform(o,l))
    N={e['id']:(e.get('tags',{}),xy(e['lon'],e['lat'])) for e in J if e['type']=='node'};W=[(e.get('tags',{}),np.array([xy(g['lon'],g['lat']) for g in e['geometry']]),e['nodes']) for e in J if e['type']=='way' and 'geometry' in e]
    P=np.array([p for t,p in N.values() if t.get('aerialway')=='pylon']).reshape(-1,2);return W,P,N
if __name__=='__main__':
    for m in D:
        W,P,N=osm(m);print('==',m,len(W),len(P))
        for l in D[m]['lifts']:
            if low(l):continue
            q=line(l);s,n=along(P,q);L=np.hypot(*np.diff(q,axis=0).T).sum();k=(abs(n)<6)&(s>0)&(s<L);b=''
            for t,g,_ in W:
                sa,na=along(g,q)
                if np.abs(na).max()<25 and np.ptp(sa)>.6*L:b+=' | '+' '.join(f'{x}={t[x]}' for x in t if x in('name','start_date','aerialway:capacity','aerialway:occupancy','manufacturer','note','opening_date'))
            print(f'  {l[0]:28}{int(k.sum()):3} pylons, len {L:5.0f} m{b}')
