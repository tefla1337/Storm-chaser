# Buildings newer than the scans, placed by eye on dated photos. Heights from their shadows (sun height worked out from the shadow's direction and the photo's date) or, where marked, guessed.
# Each: map, name, kind, src words, parts. A part: corners in map metres, z = roof height above the ground at `at`, kind flat | gable (ridge along the line a-b, rise) | shed (rise toward the point)
import json,math,numpy as np
from shadow import hmap
def box(cx,cy,L,W,az):   # L along az (degrees clockwise from north)
    a=math.radians(az);u=(math.sin(a),-math.cos(a));v=(math.cos(a),math.sin(a));return [(cx+s*u[0]*L/2+t*v[0]*W/2,cy+s*u[1]*L/2+t*v[1]*W/2) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]
def term(cx,cy,L,W,az,h=6.5):   # a lift station: long box with a low rounded roof
    a=math.radians(az);u=(math.sin(a),-math.cos(a));v=(math.cos(a),math.sin(a));P=lambda s,t:(cx+s*u[0]*L/2+t*v[0]*W/2,cy+s*u[1]*L/2+t*v[1]*W/2);O=[]
    for t0,z0,t1,z1 in((-1,-1.6,-.55,-.2),(-.55,-.2,.55,-.0),(.55,0,1,-1.6)):O.append(dict(c=[P(-1,t0),P(1,t0),P(1,t1),P(-1,t1)],zz=[z0,z0,z1,z1],h=h,at=(cx,cy)))
    return O
def gable(c,h,rise,at):  # c: four corners, ridge runs from the middle of side 0-1 to the middle of side 2-3
    m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2);r0,r1=m(c[0],c[1]),m(c[2],c[3]);return[dict(c=[c[0],r0,r1,c[3]],zz=[0,rise,rise,0],h=h,at=at),dict(c=[r0,c[1],c[2],r1],zz=[rise,0,0,rise],h=h,at=at)]
flat=lambda c,h,at:dict(c=c,zz=[0]*len(c),h=h,at=at)
H=[
('copper','The Aerie','food','photo','Opened November 2023. Placed from an August 2023 aerial photo; height worked out from its shadow.',[
  flat([(2656.4,2398),(2662,2392.5),(2680.7,2404.4),(2658.3,2439.8),(2653.3,2435.6),(2659.5,2431),(2652.4,2427.5),(2652.6,2420),(2657.6,2408.8),(2652.6,2402)],11.2,(2690,2425)),
  flat([(2680.7,2404.4),(2691.6,2414.4),(2670.5,2438.5),(2662,2441.5),(2658.3,2439.8)],6.8,(2690,2425))],'w1230158292'),
('copper',None,'lift','photo','',term(2637.6,2431,28,9.5,4,7.5),None),
('copper',None,'other','photo','',[flat(box(2626,2437,14,9.5,2),4,(2626,2437))],None),
('copper',"Koko's Hut",'food','photo','Newer than the scan. Placed from an August 2023 aerial photo; height worked out from its shadow.',[flat([(1105,934),(1124,944),(1116,958.5),(1097,950)],4.4,(1110,962))],'w1255456387'),
('copper','Tucker Mountain ski patrol','patrol','photo','Newer than the scan. Placed from an August 2023 aerial photo; height worked out from its shadow.',[dict(c=[(1286.5,5452.3),(1301.3,5452.7),(1301,5461.3),(1286.3,5461)],zz=[2.2,2.2,0,0],h=4.6,at=(1293,5464))],'w1024657228'),
('copper',None,'other','photo','',[flat([(1425.6,3357.6),(1445.9,3366.3),(1436,3392.6),(1413.6,3384)],16.8,(1436,3392))],None),
('copper',None,'lift','photo','',term(1171.5,950.5,19,6,73),'w1443365761'),('copper',None,'lift','photo','',term(2009.5,705.5,18,6,76),'w1443365762'),
('copper',None,'other','photo','',[flat([(2064.6,4927.4),(2064.6,4930.4),(2069.2,4931.1),(2069.4,4928)],3,(2067,4929))],'w1443365780'),('copper',None,'other','photo','',[flat(box(1318,5470,5,4,40),3,(1318,5470))],'w1443365781'),
('copper',None,'other','photo','',gable([(2505,668),(2503.5,680.7),(2490.5,680.3),(2492,667.5)],4.5,2,(2497,681)),'w1272956241'),
('copper',None,'other','photo','',gable(box(3019,3210,6.5,6,75),3,1.3,(3019,3211)),'w87102583'),
('abasin','Steilhang Hut','food','photo','Opened December 2022. Placed from a 2023 aerial photo; height worked out from its shadow.',gable([(1915,2066.5),(1925.5,2065.6),(1926.6,2079.4),(1916,2080.4)],2.6,2.6,(1921,2081)),'w1216124775'),
('winterpark',None,'other','guess','',[flat([(1927,1311),(1949,1297),(1954.5,1307),(1933,1320)],6,(1940,1309))],None),
('altabird','The Nest','food','photo','Opened December 2025 where Mid-Gad stood. Placed from an October 2024 photo taken with the roof on; height worked out from its shadow, and the plaza deck and glass may differ.',[
  flat([(1394.7,2559),(1419.8,2556.9),(1421.8,2582),(1397,2584)],8.3,(1407,2585)),
  flat([(1420.2,2562.5),(1445,2561),(1446.6,2585.8),(1421.9,2587.8)],2.8,(1433,2589))],'w564872333'),
('jackson',"Corbet's Cabin",'food','scan','Outline from a map, roof height from a 2021 laser scan',[dict(c=[(590.7, 1690.3), (594.7, 1700.1), (610.5, 1693.6), (611.5, 1696.1), (617.8, 1693.5), (612.8, 1681.2)],zz=[0]*6,za=3176.1)],'w401834395'),
('jackson',None,'lift','photo','',[dict(c=[(606.5,1658),(612,1655.5),(645.7,1664),(641,1681.7),(622,1676),(621,1670),(608,1666)],zz=[0]*7,za=3177),dict(c=box(635.5,1667.5,17,11,20),zz=[0]*4,za=3185)],'w1272905111'),
('steamboat',None,'lift','photo','',term(5337,3331,38,11,111,8),'w1212362006'),
]
def faces(rec):
    m=rec[0];z=hmap(m);F=[];g=[]
    for k,p in enumerate(rec[5]):
        b=p['za'] if 'za' in p else z(*p['at'])+p['h'];R=np.array([[x,y,b+dz] for (x,y),dz in zip(p['c'],p['zz'])]);a=R[1]-R[0];n=None
        for j in range(2,len(R)):
            n=np.cross(a,R[j]-R[0])
            if np.linalg.norm(n)>1:break
        n=n/np.linalg.norm(n);n=n if n[2]>0 else -n;F.append(dict(f=k,n=n.tolist(),rings=[R]));g+=[z(x,y) for x,y in p['c']]
    return F,float(min(g)),float(np.median(g))
if __name__=='__main__':
    for r in H:
        F,a,b=faces(r);print(r[0],r[1],r[2],'ground',round(a,1),round(b,1),'roof',round(max(q['rings'][0][:,2].max() for q in F)-b,1),'over the middle ground, area',round(sum(__import__('shapely').Polygon(q['rings'][0][:,:2]).area for q in F)))
