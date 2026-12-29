# export.py [map ...] : puts each lift's cable in data.json as its 4th field, [[x, height, z, r], ...], and prints where each came from
import sys,pickle,json,ast,os;from rope import *
OUT=os.environ.get('OUT',MAPS+'data.json');J=json.load(open(MAPS+'data.json'))
# scan or not: hits at OpenStreetMap's towers against 14 and 22 m beside them (arms.py)
AR={}
for x in open('arms.txt'):
    m,r=x.split(' ',1);i=r.index('{');n,k=r[:i].strip().rsplit(' ',1);AR[m,n]=(int(k),ast.literal_eval(r[i:]))
HAND={('altabird','Chickadee Lift'):None,('altabird','Snowpine Lift'):'NV_USFSR4_2_D23',('copper','American Eagle'):None,('copper','Timberline Express'):None,('winterpark','The Gondola'):'CO_DRCOG_3_2020',('copper','Kokomo Express'):None,('copper','Lumberjack'):None,('jackson','Sublette Quad Chair'):None,('jackson','Union Pass Quad'):None,('jackson','Teton Lift'):'WY_NConverse_5_2020',('highlands','Cloud Nine'):'CONMGaps24',('jackson',"Eagle's Rest"):'WY_NConverse_5_2020',('altabird','Supreme'):'NV_USFSR4_2_D23',('steamboat','Thunderhead Express'):'CONMGaps24',('steamboat','Steamboat Gondola'):'CONMGaps24',('steamboat','Wild Blue Gondola II'):'CONMGaps24'}   # looked at one by one: trees round Union Pass; towers on OpenStreetMap a few meters off at the others, or missing (Supreme)
# rebuilt after their scan, so not in it: American Eagle 2018, Timberline 2024, Kokomo 2017 (Copper, scanned Sep 2016), Chickadee 2026, Wilbere 2024 (Snowbird, scanned Aug 2023). Snowpine was built in 2018, just after that year's scan
# Supreme: scanned in 2023 with its bend; Alta took it down and put it up again on a straight line in summer 2025 (same stations, mostly the same towers, new footings). So: OpenStreetMap's straight line, each tower
# as far along and as high over the ground as the scan had it. An estimate until a newer scan
MOVED={('altabird','Supreme'):('M4801 1492L5249 1765L6154 2156','M4802 1492L6154 2156')}
MEND={('steamboat','Storm Peak Express'):(300,560)}   # between these meters the fit put a tower 150 ft up on nothing; OpenStreetMap's towers with typical heights there
rows=[];SV=[]
for m in (sys.argv[1:] or J):
    B=Base(m)
    for i,l in enumerate(J[m]['lifts']):
        if low(l):continue
        mv=MOVED.get((m,l[0]))
        if mv:l=[l[0],mv[0],*l[2:]]
        q=line(l)
        if 'tram' in l[2]:
            d=pickle.load(open(f'fit/tram-{m}.pkl','rb'));T=[[*p,y,r] for p,y,r in zip(d['xy'],d['y'],np.r_[4000,d['R']])];src='scan';kn=np.c_[d['T'],d['y']]
        else:
            d=pickle.load(open(f'fit2/{m}-{i}.pkl','rb'));no,ar=AR[m,l[0]];best=max(ar,key=lambda k:ar[k][0]-ar[k][1],default=None);k=None
            if best and ar[best][0]>=.4 and ar[best][0]-ar[best][1]>=.19:k=best
            k=HAND.get((m,l[0]),k)
            r=d['r'][k];kn=r['kn']
            if (m,l[0]) in MEND:a,b=MEND[m,l[0]];e=d['r'][None]['kn'];kn=np.array(sorted([*map(tuple,kn[(kn[:,0]<=a)|(kn[:,0]>=b)][:,:2]),*map(tuple,e[(e[:,0]>a)&(e[:,0]<b)][:,:2])]))
            cum=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
            def at(s):
                s=np.atleast_1d(s);p=np.c_[np.interp(s,cum,q[:,0]),np.interp(s,cum,q[:,1])]
                if k:
                    j=np.clip(np.searchsorted(cum,s,'right')-1,0,len(q)-2);u=np.diff(q,axis=0)[j];u/=np.hypot(*u.T)[:,None];I=r['info'];p+=np.c_[-u[:,1],u[:,0]]*(I['a']+(I['b']-I['a'])*s/r['LEN'])[:,None]
                return p
            S=list(kn[:,0])
            for s in cum[1:-1]:      # where the line bends between two supports, a point more on the same curve
                a=max(t for t in S if t<=s);b=min(t for t in S if t>=s)
                if b>a:
                    P=at([a,s,b]);e=P[2]-P[0];w=P[1]-P[0];off=abs(e[0]*w[1]-e[1]*w[0])/np.hypot(*e)
                    if off>1.5:S=sorted(S+[s])
            S=np.array(S);z=rope_at(kn,r['info']['R'],S);T=[[*p,y,r['info']['R']] for p,y in zip(at(S),z)];src='scan' if k else 'towers' if no else 'typical'
        now=l
        if mv:
            now=[l[0],mv[1],l[2]];a,b=line(now);e=np.hypot(*(b-a));w=(b-a)/e;N=[]
            for x,z,y,r in T:p=a+w*np.clip((np.array([x,z])-a)@w,0,e);N.append([*p,y-float(B(x,z))+float(B(*p)),r])
            T=N;src='moved'
        SV.append((m,l[0],{'scan':'measured','towers':'mapped towers, typical heights','typical':'typical towers and heights','moved':'measured, then moved to the new line'}[src],'' if src in('towers','typical') else 'USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019 and NV_USFSR4_2_D23' if 'tram' in l[2] and m=='altabird' else 'WY_NConverse_3_2020 and _5_2020' if 'tram' in l[2] else k))
        T=[[round(float(x),1),round(float(y),1),round(float(z),1),int(round(R))] for x,z,y,R in T];J[m]['lifts'][i]=[*now[:3],T]
        P=np.array(T);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,[0,2]],axis=0).T))];g=np.linspace(0,s[-1],400);zz=np.interp(g,s,P[:,1]);c=np.clip(np.searchsorted(s,g,'right')-1,0,len(s)-2);L=np.diff(s)[c];v=(g-s[c])/L;zz-=L*L/2/P[c+1,3]*v*(1-v);h=zz-B(np.interp(g,s,P[:,0]),np.interp(g,s,P[:,2]));V,y,_=page(l,B);old=y-V[:,1]
        rows.append((m,l[0],src,old.max()*3.281,h.max()*3.281,h[20:-20].min()*3.281,np.median(h)*3.281,len(T)));print('%-10s %-28s %-8s was up to %4.0f ft, now %4.0f  lowest %3.0f  middle %3.0f  points %d'%rows[-1])
pickle.dump(rows,open('rows.pkl','wb'));json.dump(J,open(OUT,'w',encoding='utf8'),separators=(',',':'),ensure_ascii=False);print(OUT,os.path.getsize(OUT),os.path.getsize(MAPS+'data.json'))

if not sys.argv[1:]:open('cables.csv','w',encoding='utf8').write('map,lift,cable,scan\n'+''.join(','.join('"%s"'%v if ',' in v else v for v in r)+'\n' for r in SV))
