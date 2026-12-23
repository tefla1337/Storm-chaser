# Files for the 3D page: aerial photo, relief, wind sprite, height grid and data.json, all on one crop per mountain.
import re,json
s=open('draw.py').read()
s=s.replace("-22\n","-32\n").replace("+22\n","+32\n")
s=s.replace("x0,y0=max(0,int(x0))","B=dict(highlands=(185,160,455,790),copper=(295,255,761,840),abasin=(235,246,570,627),jackson=(267,233,748,626),steamboat=(0,331,657,863)).get(n)\n    if B:x0,y0,x1,y1=min(x0,B[0]),min(y0,B[1]),max(x1,B[2]),max(y1,B[3])\n    L={k:v for k,v in lifts.items() if k in L or (n=='highlands' and k in('Exhibition','Thunderbowl'))}\n    x0,y0=max(0,int(x0))")
# whole lift network at Steamboat and Snowmass, whose lower lifts run past the areas; surface lifts and lift types come from the raw OSM tags
s=s.replace("    lp=np.array","    if n in('steamboat','snowmass'):L=dict(lifts)\n    KD,extra=kinds(n,X0,Y0,Z)\n    lifts.update({k:v for k,v in extra.items() if n in('copper','snowmass') and k in('Celebrity Ridge','Scooper')});L.update({k:lifts[k] for k in('Celebrity Ridge','Scooper') if k in lifts})\n    lp=np.array",1)
s=s.replace("[[k,''.join(pt(q) for q in v)] for","[[k,''.join(pt(q) for q in v),KD.get(k,'')] for")
import glob,xml.etree.ElementTree as ET
from pyproj import Transformer
def kinds(n,X0,Y0,Z):
    t=Transformer.from_crs(4326,26900+Z,always_xy=True);kd={};ex={}
    for f in glob.glob(n+'-?.osm'):
        r=ET.parse(f).getroot();P=None
        for w in r.iter('way'):
            T={x.get('k'):x.get('v') for x in w.findall('tag')};a=T.get('aerialway');nm=T.get('name') or T.get('piste:name')
            if not a or not nm:continue
            kd[nm]=dict(chair_lift='chairlift',gondola='gondola',cable_car='tram',mixed_lift='chairs and cabins',platter='surface lift',drag_lift='surface lift').get(a,'T-bar' if a=='t-bar' else kd.get(nm,''))
            if a=='platter' and nm not in ex:
                P=P or {q.get('id'):(float(q.get('lon')),float(q.get('lat'))) for q in r.iter('node')}
                ex[nm]=[[((x-X0)/10,(Y0-y)/10) for x,y in(t.transform(*P[k.get('ref')]) for k in w.findall('nd') if k.get('ref') in P)]]
    return kd,ex
s=s.replace("    H,Wd=","""    e=np.round(c*10).astype('u2');Image.fromarray(np.dstack([e>>8,e&255,e*0]).astype('u1')).save(f'site/{n}-h.png')
    BOX[n]=[X0+x0*10,Y0-y1*10,X0+x1*10,Y0-y0*10,26900+Z]
    SL=np.degrees(np.arctan(np.hypot(*np.gradient(z,10,10))))
    def st(a):
        im=Image.new('L',(nx,ny));dr=ImageDraw.Draw(im)
        for r in a['runs']:
            for q,cl,_ in runs[r]:
                if cl:dr.polygon(q,fill=1)
                dr.line(q,fill=1,width=4)
        m=np.array(im)>0;return [int(round(float(np.percentile(z[m],p))*3.281/50)*50) for p in(3,97)]+[int(np.median(SL[m])),int(np.percentile(SL[m],90))]
    H,Wd=""",1)
s=s.replace("r=a['runs'])","r=a['runs'],e=st(a))").replace("OUT[n]=dict(","OUT[n]=dict(nx=x1-x0,ny=y1-y0,")
s=s.replace("lifts=[[k,","**ground(n,X0,Y0,Z,x0,y0,x1,y1,lifts),lifts=[[k,")
from shapely.geometry import LineString,Polygon,MultiLineString,box as sbox
from shapely.ops import linemerge,unary_union
# base areas: name, and the lift whose lowest end marks it
BASE=dict(copper=[('Center Village','American Eagle'),('East Village','Super Bee'),('West Village','Woodward Express')],winterpark=[('Winter Park base','The Gondola'),('Mary Jane base','Super Gauge Express')],abasin=[('A-Basin base','Black Mountain Express')],
 steamboat=[('Steamboat Square','Steamboat Gondola')],snowmass=[('Base Village','Elk Camp Gondola'),('Two Creeks base','Two Creeks')],highlands=[('Highlands base','Exhibition')],
 altabird=[('Alta, Wildcat base','Wildcat'),('Alta, Albion base','Sunnyside'),('Snowbird Center','Aerial Tram'),('Snowbird, Creekside','Gadzoom')],jackson=[('Teton Village','Aerial Tram')])
MAIN=('UT 210','WY 390','Mary Jane Road','Maroon Creek Road','Brush Creek Road','Owl Creek Road','Wood Road','Mount Werner Road','Mount Werner Circle','Burgess Creek Road','Copper Road')
SHIELD={'I 70':'I-70','SR 210':'UT 210'}
def ground(n,X0,Y0,Z,x0,y0,x1,y1,lifts):
    t=Transformer.from_crs(4326,26900+Z,always_xy=True);P={};W={};RL=[]
    for f in glob.glob(n+'-?.osm'):
        r=ET.parse(f).getroot()
        for q in r.iter('node'):P[q.get('id')]=(float(q.get('lon')),float(q.get('lat')))
        tg=lambda w:{x.get('k'):x.get('v') for x in w.findall('tag')}
        for w in r.iter('way'):W[w.get('id')]=([k.get('ref') for k in w.findall('nd')],tg(w))
        for w in r.iter('relation'):
            T=tg(w)
            if T.get('amenity')=='parking':RL.append((T,[m.get('ref') for m in w.findall('member') if m.get('type')=='way' and m.get('role')!='inner']))
    g=lambda ids:[((x-X0)*1.-x0*10,(Y0-y)*1.-y0*10) for x,y in(t.transform(*P[i]) for i in ids if i in P)]
    B=sbox(0,0,(x1-x0)*10,(y1-y0)*10);S=lambda q:'M'+'L'.join('%d %d'%p for p in q);RD={};LOT=[]
    for ids,T in W.values():
        h=T.get('highway');nm=SHIELD.get(T.get('ref'),T.get('ref') if h in('motorway','trunk','primary','secondary') else None) or T.get('name')
        if (h in('motorway','motorway_link','trunk','primary','secondary','tertiary') or (h=='unclassified' and nm=='Winter Park Drive')) and nm!='Albion Basin Road':
            q=g(ids)
            if T.get('ref')=='SR 210' or nm=='Little Cottonwood Canyon':nm='UT 210'
            if nm and nm.startswith('CR '):nm=T.get('name') or nm
            if len(q)>1 and LineString(q).intersects(B):RD.setdefault((nm or '',1 if h in('motorway','trunk','primary') or nm in MAIN else 2),[]).append(LineString(q))
    for T,qs in [(T,[g(ids)]) for ids,T in W.values() if T.get('amenity')=='parking']+[(T,[g(W[m][0]) for m in ms if m in W]) for T,ms in RL]:
        nm=T.get('name') or ''
        if T.get('access') in('private','no') or re.search('Trailhead|TH Park|Lake|Drop-Off',nm):continue
        ls=linemerge(qs) if len(qs)>1 else LineString(qs[0]) if len(qs[0])>3 else None
        for l in(getattr(ls,'geoms',[ls]) if ls is not None else []):
            if len(l.coords)<4:continue
            p=Polygon(l).buffer(0)
            if p.area<(900 if nm else 2500) or not p.intersects(B):continue
            c=p.intersection(B).representative_point();nm=re.sub(' Parking( Lot)?$','',nm);nm=nm and re.sub('lot$','Lot',nm);nm=nm+' Lot' if nm and not re.search('Lot|Garage',nm) else nm
            for w in getattr(p,'geoms',[p]):LOT.append([nm,S(w.simplify(2).exterior.coords)+'Z',round(p.area),round(c.x),round(c.y)])
    R=[]
    for(nm,k),ls in RD.items():
        m=unary_union(ls).intersection(B.buffer(-5));m=linemerge(m) if m.geom_type=='MultiLineString' else m
        d=''.join(S(l.simplify(2).coords) for l in getattr(m,'geoms',[m]) if l.geom_type=='LineString' and l.length>20)
        if d:R.append([nm,d,k])
    A=[]
    ZD=tifffile.imread(n+'-dem.tif')
    for nm,l in BASE[n]:
        e=[p for q in lifts[l] for p in(q[0],q[-1])];p=min(e,key=lambda p:ZD[min(ZD.shape[0]-1,max(0,int(p[1]))),min(ZD.shape[1]-1,max(0,int(p[0])))]);A.append([nm,round((p[0]-x0)*10),round((p[1]-y0)*10)])
    print('  ',[r[0] for r in R],len(LOT),[l[0] for l in LOT],A);return dict(roads=R,lots=LOT,bases=A)
s=s.replace("import re;OUT={}","import re;OUT={};BOX={}")+"json.dump(BOX,open('box.json','w'))\n"
exec(compile(s,'draw3','exec'))
