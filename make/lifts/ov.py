import json,subprocess
from pyproj import Transformer
B=json.load(open(__import__('os').path.abspath(__file__+'/../../..')+'/make/box.json'));H=['https://overpass.private.coffee/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass-api.de/api/interpreter']
for m,(a,b,c,d,s) in B.items():
    import os,time
    if m=='snowmass' or os.path.exists(f'osm-{m}.json'):continue
    time.sleep(20)
    T=Transformer.from_crs(s,4326,always_xy=True);P=[T.transform(x,y) for x in(a,c) for y in(b,d)]
    bb='%f,%f,%f,%f'%(min(p[1] for p in P),min(p[0] for p in P),max(p[1] for p in P),max(p[0] for p in P))
    q=f'[out:json][timeout:90];(way["aerialway"]({bb}););out body geom;node["aerialway"]({bb});out body;'
    for h in H:
        r=subprocess.run(['curl','-s','-m','60','--data-urlencode','data='+q,h,'-A','map-build'],capture_output=True).stdout
        try:J=json.loads(r);open(f'osm-{m}.json','wb').write(r);print(m,len(J['elements']),h);break
        except Exception as e:print(m,h,r[:80])
