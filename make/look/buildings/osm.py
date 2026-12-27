import json,sys,urllib.parse,subprocess
from pyproj import Transformer
B=json.load(open('/home/user/maps/make/box.json'))
def go(m):
    a,b,c,d,s=B[m];T=Transformer.from_crs(s,4326,always_xy=True);P=[T.transform(x,y) for x in(a,c) for y in(b,d)]
    bb='%f,%f,%f,%f'%(min(p[1] for p in P),min(p[0] for p in P),max(p[1] for p in P),max(p[0] for p in P))
    q=f'[out:json][timeout:90];(way["building"]({bb});relation["building"]({bb});nwr["amenity"~"restaurant|cafe|bar|fast_food|ski_|toilets|shelter|first_aid|pub"]({bb});nwr["emergency"~"ski_patrol|first_aid|mountain_rescue"]({bb});nwr["tourism"~"alpine_hut|wilderness_hut|information|hotel|viewpoint"]({bb});nwr["office"]({bb});nwr["shelter"]({bb});nwr["name"~"patrol|lodge|warming|hut|cabin|yurt",i]({bb}););out meta geom;'
    for h in('https://overpass.private.coffee/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
        r=subprocess.run(['curl','-s','-m','50','--data-urlencode','data='+q,h,'-A','map-build'],capture_output=True).stdout
        try:J=json.loads(r);open(f'osm/{m}.json','wb').write(r);print(m,len(J['elements']),h);return
        except Exception as e:print(m,h,r[:100])
go(sys.argv[1])
