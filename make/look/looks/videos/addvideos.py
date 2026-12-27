# addvideos.py <local.json in> <out>: puts the videos on Alta's, Snowbird's and Copper's spots (field v). Seconds read from stills 0.5 s apart on Dec 26 2026; all 720p or better
import json,sys
L=json.load(open(sys.argv[1],encoding='utf-8'));Y='https://www.youtube.com/watch?v=';TR=Y+'N8FHKwmTJOk'
v=lambda i,h,w,s=None:dict(u=Y+i,h=h,**({} if s is None else dict(s=s)),w=w)
tram=lambda h,s,n:dict(u=TR,h=h,s=s,w=f'seen from the tram, number {n}')
V={'altabird':{
'Forbidden Zone':[dict(u=TR,h=41,s=40,w='seen from the tram, outlined in red')],
'Shoulder and Baby Triple':[dict(u=TR,h=44,s=43,w='seen from the tram, numbers 9 and 10')],'Girlfriend Chute':[tram(49,48,11)],'Center Line':[tram(53,52,13)],'Reef Chute':[tram(58.5,57.5,15)],
'Ivory Tower':[tram(66,65,17)],'Elevator Shaft':[tram(69,68.5,16)],
'Death Chute':[v('oiPSyTrBugw',107,'helmet view off the Nose, one of its drops',102),tram(73,72.5,18)],
'Flying Squirrel':[v('yfywQeU2QnE',68,'helmet view')],
'Broom Closet':[v('jAk8iWp5M_U',81.7,'filmed from below',78.5)],
'Diving Board':[v('JgDQSUYX63U',9.5,'helmet view')],
'The Wave':[v('V44jmx65qbo',3.6,'double backflip, drone view')],
'Big Kong':[v('pGqZv89W8eU',6.3,'filmed from below'),v('RtF_paZrSIw',27.6,'filmed from below')],
'Dogleg':[v('ZJ_10Y1NVi4',311,'helmet view, named on screen',308)],
"Perla's":[v('vxRWlArjCDg',52,'filmed from the side, named on screen',51.5)]},
'copper':{
'Bush jump':[v('qv0Pi2u4OUI',14.5,'helmet view')],'Upper bush hit':[v('qv0Pi2u4OUI',3.6,'helmet view, the skier ahead goes first')],
'Onion Roll':[v('fO7okipIuhA',.3,'backflip, filmed from the side')],'Contest rock':[v('PYdsgqJ6xQs',18.3,'drone view',16.7)]}}
for m,d in V.items():
    N={l['n']:l for l in L[m]}
    for n,q in d.items():N[n]['v']=q   # stops if a name has changed
json.dump(L,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({m:(sum('v' in l for l in a),len(a)) for m,a in L.items()})
