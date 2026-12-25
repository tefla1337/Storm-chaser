# building outlines and lift stations from OpenStreetMap, in map meters from the NW corner. getbuilt.py <map>... -> osmb/<map>.json
import sys,json,time,urllib.request,xml.etree.ElementTree as ET,concurrent.futures as cf,numpy as np
from pyproj import Transformer
B=json.load(open('/root/w/sm/make/box.json'))
def get(b,dp=0):
    for k in range(4):
        try:return [urllib.request.urlopen(urllib.request.Request('https://api.openstreetmap.org/api/0.6/map?bbox=%.5f,%.5f,%.5f,%.5f'%b,headers={'User-Agent':'terrain-map-script/1.0'}),timeout=90).read()]
        except urllib.error.HTTPError as e:
            if e.code==400 and dp<5:x=(b[0]+b[2])/2;y=(b[1]+b[3])/2;return [r for q in((b[0],b[1],x,y),(x,b[1],b[2],y),(b[0],y,x,b[3]),(x,y,b[2],b[3])) for r in get(q,dp+1)]
            err=e;time.sleep(4+4*k)
        except Exception as e:err=e;time.sleep(4+4*k)
    raise err
for m in sys.argv[1:]:
    a,b,c,d,crs=B[m];T=Transformer.from_crs(crs,4326,always_xy=True);U=Transformer.from_crs(4326,crs,always_xy=True);x=[T.transform(*p) for p in((a,b),(a,d),(c,b),(c,d))];l0,l1=min(p[0] for p in x),max(p[0] for p in x);p0,p1=min(p[1] for p in x),max(p[1] for p in x);n=4
    J=[(l0+(l1-l0)*i/n,p0+(p1-p0)*j/n,l0+(l1-l0)*(i+1)/n,p0+(p1-p0)*(j+1)/n) for i in range(n) for j in range(n)]
    with cf.ThreadPoolExecutor(2) as P:R=[r for q in P.map(get,J) for r in q]
    N={};W={};S=set()
    for r in R:
        t=ET.fromstring(r)
        for q in t.iter('node'):
            N[q.get('id')]=(float(q.get('lon')),float(q.get('lat')))
        for w in t.iter('way'):
            g={k.get('k'):k.get('v') for k in w.iter('tag')};nd=[k.get('ref') for k in w.iter('nd')]
            if 'building' in g:W[w.get('id')]=nd
            if 'aerialway' in g and g['aerialway']!='pylon' and nd:S|={nd[0],nd[-1]}
    f=lambda k:(lambda p:(round(p[0]-a,1),round(d-p[1],1)))(U.transform(*N[k]));o=dict(b=[[f(k) for k in w if k in N] for w in W.values()],s=[f(k) for k in S if k in N]);json.dump(o,open(f'/root/w/osmb/{m}.json','w'));print(m,len(o['b']),'buildings',len(o['s']),'lift ends',flush=True)
