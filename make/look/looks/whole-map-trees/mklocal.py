# mklocal.py: writes local.json from lines.json (the chutes traced from the tram video) and the jumps found in the heights
import json,numpy as np
from solve import H
L=json.load(open('lines.json'));out=[]
AT={'Shoulder and Baby Triple':1,'Girlfriend Chute':.8,'Center Line':.42,'Reef Chute':.62,'Elevator Shaft':.35,'Ivory Tower':.75,'Death Chute':.35}   # where along the line its name hangs
N={'Forbidden Zone: The Shoulder':('Shoulder',30,0),'Forbidden Zone: Baby Triple':('Shoulder and Baby Triple',30,0),'Forbidden Zone: Girlfriend Chute':('Girlfriend Chute',45,0),'Forbidden Zone: Center Line':('Center Line',110,0),'Forbidden Zone: Reef Chute':('Reef Chute',45,0),'Elevator Shaft':('Elevator Shaft',110,1),'Ivory Tower':('Ivory Tower',45,0),'Death Chute':('Death Chute',110,1)}
for n,(s,tail,big) in N.items():
    if 'Shoulder' in n: continue   # 10 ft from Baby Triple, closer than we can place either: one line for both
    P=np.array(L[n]);k=len(P)-(110-tail)//2;P=P[:k];d=np.r_[0,np.hypot(*np.diff(P,axis=0).T).cumsum()];h=H(P[:,0],P[:,1])
    st=max(np.degrees(np.arctan2(h[i]-np.interp(d[i]+8,d,h),8)) for i in range(len(d)) if d[i]+8<=d[-1])
    fz='Forbidden Zone' in n;top=int(round(h[0]*3.28084/10)*10)
    p='M'+'L'.join('%.1f %.1f'%tuple(q) for q in P)
    t=('one of the Forbidden Zone lines, ' if fz else 'chute off the Cirque Traverse, ')+f'top about {top:,} ft, {int(round(st/5)*5)}° at its steepest here. Often skied straight, over rock or a small drop. Not on the resort map; placed from a local\'s video, within about 20 ft'
    if 'Baby' in s: t='two Forbidden Zone lines side by side, about 10 ft apart, so one line stands for both. '+'T'+t[t.index('top about')+1:]
    a=P[int(AT.get(s,.5)*(len(P)-1))];out.append(dict(n=s,k='line',p=p,x=round(float(a[0]),1),y=round(float(a[1]),1),t=t,f=[0,1100] if big else [0,480]))
out.insert(0,dict(n='Forbidden Zone',k='line',x=2064,y=2958,t='short, steep lines through the cliff band just past the Elevator, off the Cirque Traverse. Zoom in for each one',f=[480,1100]))
def drop(x,y,hd,r=10): a=np.radians(hd);return float((H(x,y)-H(x+np.sin(a)*r,y-np.cos(a)*r))[0]*3.28084)
fs=(2661,2397,304);print('flying squirrel drop',[round(drop(*fs,r)) for r in(6,8,10,14,18)])
out+=[dict(n='Flying Squirrel',k='jump',x=2661,y=2397,t='jump off a nose with trees, below the Mid-Baldy Traverse. Skiers call it 40 to 60 ft; the ground here falls about 50 ft in 30 ft. Spot confirmed by a Snowbird skier'),
 dict(n='Broom Closet',k='jump',x=2592,y=2351,t='cliff into a corner beside a rock wall, often the last hit of a Mount Baldy freeride run. The ground here falls about 30 to 40 ft in 20 ft. Matched to a video shot from below'),
 dict(n='Blonde Rocks',k='jump',x=2746,y=2438,g=1,t='two short cliff bands, one under the other, on Fields of Glory. Our best match, please correct it if it is off'),
 dict(n='Diving Board',k='jump',x=5900.8,y=2046.3,t='narrow rock that sticks out between big trees, right under the Supreme lift\'s cables. The ground here falls about 30 to 40 ft in 20 ft. Matched to a helmet video by its trees and cables'),
 dict(n='The Wave',k='jump',x=2185,y=4107,t='long roll of snow with a natural lip, hit with a long run-in from Road to Provo. The lip is snow, so it changes through the winter; below it the slope falls about 40 ft in 80 ft. Matched to a drone video by the ridges behind it'),
 dict(n='Big Kong',k='jump',x=1195,y=3684,g=1,t='drop between two rock outcrops, just skier\'s left of Upper Bassackwards near its start. The ground here falls about 30 ft in 20 ft. Placed from a local\'s directions and three videos, so our best match'),
 dict(n='Amphitheater',k='area',x=2560,y=2300,f=[260,1100],t='the zone around the horseshoe of cliffs at the bottom of Fields of Glory and Thanks for the Memories. Broom Closet is on its south side')]
import sys;sys.path.insert(0,'/root/w/h-names')
from route import route,HT
for n,pts,at,say in(('Dogleg',[(3182,2566),(3215,2536),(3275,2495)],.55,'splits off Little Chute to skier\'s right about a third of the way down, then runs beside it. It crosses a rock rib. Placed from skiers\' descriptions, so our best match'),
 ("Perla's",[(3352,2692),(3340,2628),(3347,2590),(3347,2520)],.45,'funnel from the low spot on the ridge before Baldy\'s summit, wider and less steep on top than Main or Little Chute. Placed from skiers\' descriptions, so our best match'),
 ("Sneaky Pete's",[(4358,2606),(4368,2585),(4400,2552)],.6,'short chute beside the big cliff under Devil\'s Castle, in the Cecret Chutes. Matched to a photo; not Snowbird\'s run Sneaky Pete')):
    P=route(pts);h=HT(P[:,0],P[:,1]);d=np.r_[0,np.hypot(*np.diff(P,axis=0).T).cumsum()];st=max(np.degrees(np.arctan2(h[i]-np.interp(d[i]+8,d,h),8)) for i in range(len(d)) if d[i]+8<=d[-1]);a=P[int(at*(len(P)-1))]
    print(n,len(P),round(st),'climb',round(float(np.maximum(0,np.diff(h)).sum()),1))
    out.append(dict(n=n,k='line',**({} if 'Pete' in n else dict(g=1)),p='M'+'L'.join('%.1f %.1f'%tuple(q) for q in P),x=round(float(a[0]),1),y=round(float(a[1]),1),f=[0,1000],t=f"{say}. Top about {int(round(h[0]*3.28084/10)*10):,} ft, {int(round(st/5)*5)}° at its steepest here"))
print('blond',round(drop(2758,2436,305)),round(drop(2733,2437,315)))
json.dump({'altabird':out},open('/root/w/local.json','w'),ensure_ascii=False,separators=(',',':'))
for o in out: print(o['n'],'|',o['t'])
