# depths.json for all eight maps, from stations.json and the words here. mkdepths.py <out> [map...]
import json,sys
J=json.load(open('/root/w/src/stations.json'));A=json.load(open('/root/w/src/depths.json'))
BASE='How snow fills gullies and lies on steep ground was fitted to NASA’s laser scan of Snowbird on March 18, 2021, and checked at Cameron Pass, Colorado, on the next day. That check had too little ground over 44° to test it there. Ruts and small bumps fill in as the snow gets deeper.'
THIN=' Snow under 27 inches is thinner than either scan could check, and bushes and small rocks are not drawn, so expect it rougher than this.'
LOW=' %s that means under 27 inches, thinner than either scan could check, and bushes and small rocks are not drawn, so expect it rougher than this down there.'
BIG=' Much of the mountain is then deeper than any scan we could check against, so cliffs and gullies are a rougher guess.'
JUMP=' The station jumped 24 inches overnight that day, so the true depth may have been nearer 88.'
WIND=' Which ridges the wind keeps thin comes from satellite pictures of ordinary midwinters.'
# station words, date and year for the record, first year of depth readings, extra note
S=dict(copper=('at the Copper Mountain snow station, 10,500 feet','March 8, 2019',2005,WIND),
 winterpark=('at the Berthoud Summit snow station, 11,300 feet','April 30, 2011',2002,WIND),
 abasin=('at the Grizzly Peak snow station by A-Basin, 11,110 feet','May 1, 2011',2000,''),
 steamboat=('at the Tower snow station on Buffalo Pass, 10,610 feet, a much snowier spot than the resort','May 2, 2011',2004,' Depth lower down follows the Rabbit Ears and Dry Lake stations, and the top of the resort is drawn nearly as deep as Tower.'),
 snowmass=('at the Independence Pass snow station east of Aspen, 10,570 feet','April 10, 2008',2006,' Four other stations around Aspen were at about the same share of average on December 24.'),
 highlands=('at the Independence Pass snow station east of Aspen, 10,570 feet','April 10, 2008',2006,' Four other stations around Aspen were at about the same share of average on December 24.'),
 jackson=('at the Phillips Bench snow station near Teton Pass, 8,170 feet','March 17, 2014',2002,' Phillips Bench sits below the middle of the resort, so the top is drawn with more snow than that and the village with less.'))
r=lambda x:int(x+.5);O={}
for m,(w,dt,y,ex) in S.items():
    n,a,t=(r(J[m][k]['inch']) for k in('now','avg','rec'))
    O[m]=dict(at=f'Only the ground you zoom in on changes, and the mountain behind it stays in the usual view.',how=BASE+ex,d=[
     [f'd{n}',f'Dec 24, {n} in',f'Based on {n} inches {w}, as on December 24, 2026.'+(THIN if m in('copper','winterpark','abasin','snowmass','highlands') else LOW%('Below about 10,000 feet' if m=='steamboat' else 'Low on the mountain'))],
     ['',f'Average Feb 1, {a} in',f'Based on {a} inches {w}, the middle value for February 1. This is the usual view.'],
     [f'd{t}',f'Record, {t} in',f'Based on {t} inches {w}, as on {dt}, the most since its depth record began in {y}.'+(JUMP if m in('snowmass','highlands') else '')+(BIG if m not in('copper','winterpark') else '')]])
A['altabird']['how']=BASE;O['altabird']=A['altabird'];k=sys.argv[2:] or list(O);json.dump({m:O[m] for m in k},open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
