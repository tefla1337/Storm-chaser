# bld/<map>.pkl + hand.py + names.json -> out/<map>-bld.json, what the page draws. export.py <map>...
import sys,json,pickle,base64,numpy as np,shapely
from shapely.geometry import Polygon,Point
from hand import H,faces
from near import *
from shadow import hmap
SRC={'copper':'Shape from a 2016 laser scan','abasin':'Shape from a 2016 laser scan','winterpark':'Shape from a 2020 laser scan','steamboat':'Shape from a 2020 laser scan','steamboat24':'Shape from a 2024 laser scan','highlands':'Shape from a 2024 laser scan','altabird':'Shape from a 2018 laser scan','altabird2':'Shape from a 2023 laser scan','jackson':'Shape from a 2020 laser scan','jackson3':'Shape from a 2021 laser scan'}
SAY=json.load(open('say.json'));N=json.load(open('names.json'));DROP={'winterpark':['a3618_843']}
# ground cleared for a new building after the tree scan, as the photo shows it: x0,y0,x1,y1
CLEAR={'copper':[[2622,2380,2700,2458],[1404,3356,1460,3402]],'altabird':[[1386,2540,1452,2587]]}
ROOF={'The Nest':[62,64,68],"Koko's Hut":[150,148,142]}
def run(m):
    X=pickle.load(open(f'bld/{m}.pkl','rb'));C=np.load(f'col_{m}.npy');z=hmap(m);L=ln(m,'lifts');ends=[]
    import re
    for r in D[m]['lifts']:
        q=[(float(x),float(y)) for x,y in re.findall(r'(-?[\d.]+) (-?[\d.]+)',r[1])];ends+=[q[0],q[-1]]
    hs=[r for r in H if r[0]==m];rep={r[6] for r in hs if r[6]};foot=shapely.unary_union([Polygon(p['c']) for r in hs for p in r[5]] or [Point(-99,-99)]);B=[]
    nm=dict(N.get(m,{}))
    for k in [k for k in nm if k[0]=='@']:
        x,y=map(float,k[1:].split(','));b=min(X,key=lambda q:q[2].distance(Point(x,y))+(q[3] is None)*99);nm[b[0]]=nm[k]
    used=set()
    for i,n,P,F,g0,gm,np_,src in X:
        if i in rep or i in DROP.get(m,[]):continue
        if not F:
            if P.area<150 or m!='copper':continue
            c=np.array(P.simplify(.8).exterior.coords)[:-1];b=z(P.centroid.x,P.centroid.y);F=[dict(n=[0,0,1],rings=[np.c_[c,np.full(len(c),b+8.5)]])];src='guess'   # a house newer than the scan: its outline, height guessed
        U=shapely.unary_union([Polygon(q['rings'][0][:,:2]).buffer(0) for q in F])
        if U.is_empty or U.intersection(foot).area>.2*U.area:continue
        B.append((i,n,F,U,src))
    for r in hs:
        F,_,_=faces(r);B.append(('hand:'+(r[1] or ''),r[1],F,shapely.unary_union([Polygon(q['rings'][0][:,:2]).buffer(0) for q in F]),'hand:'+r[3]+'|'+r[4]))
    # the snow drawn on the ground is a winter's worth and the scans are of bare ground, so a one-story hut would drown: lift it until its roof stands 2.4 m out, as if the snow round it were dug away
    B2=[];cutn=0
    for i,n,F,U,src in B:
        # treetops over a roof came out as tall little faces: bring those down to the roof
        A=[Polygon(q['rings'][0][:,:2]).area for q in F];M=[float(np.median(q['rings'][0][:,2])) for q in F];o=np.argsort(M);zm=M[o[np.searchsorted(np.cumsum(np.array(A)[o]),sum(A)/2)]];G=[]
        for q,a,mz in zip(F,A,M):
            if src[:4]!='hand' and a<.4*sum(A) and (mz-zm>5 and sum(A)<1000 or mz-zm>9 and a<60):q=dict(q,rings=[np.c_[r[:,:2],np.full(len(r),zm)] for r in q['rings']]);cutn+=1
            else:q=dict(q,rings=[np.c_[r[:,:2],np.minimum(r[:,2],zm+(8 if sum(A)<1000 else 30))] for r in q['rings']]) if src[:4]!='hand' else q
            G.append(q)
        F=G
        r=np.concatenate([q['rings'][0] for q in F]);up=float(np.percentile(r[:,2],60)-np.median([z(x,y) for x,y,_ in r]));k=float(np.clip(2.4-up,0,2.2));F=[dict(q,rings=[a+[0,0,k] for a in q['rings']]) for q in F] if k>0 else F;B2.append((i,n,F,U,src))
        if k>.8:print('  lifted',i,n,[int(U.centroid.x),int(U.centroid.y)],round(k,1))
        zz=np.concatenate([q['rings'][0] for q in F])[:,2]
        if src[:4]!='hand' and np.ptp(zz)>17 and U.area<1000:print('  tall',i,n,[int(U.centroid.x),int(U.centroid.y)],round(U.area),round(float(np.ptp(zz)),1))
    B=B2;print('  treetops brought down:',cutn)
    O=[];V=[];R=[];tot=0
    for i,n,F,U,src in B:
        c=U.representative_point() if U.geom_type=='Polygon' else U.centroid;cx,cy=round(c.x,1),round(c.y,1);zz=np.concatenate([r for q in F for r in q['rings']])[:,2];b=min(z(x,y) for q in F for x,y,_ in q['rings'][0]);h0=round(b-6,1)
        E={}
        rd=lambda p:(round(p[0]*10),round(p[1]*10))
        for fi,q in enumerate(F):
            for r in q['rings']:
                for a in range(len(r)):p,s=r[a],r[(a+1)%len(r)];E.setdefault((min(rd(p),rd(s)),max(rd(p),rd(s))),[]).append((fi,rd(p),p[2],s[2]))
        cnt=[]
        for fi,q in enumerate(F):
            cnt.append([len(r) for r in q['rings']])
            for r in q['rings']:
                for a in range(len(r)):
                    p,s=r[a],r[(a+1)%len(r)];o=[e for e in E[(min(rd(p),rd(s)),max(rd(p),rd(s)))] if e[0]!=fi];w0=w1=255
                    if o:
                        e=o[0];za,zb=(e[2],e[3]) if e[1]==rd(p) else (e[3],e[2]);d0,d1=p[2]-za,s[2]-zb;w0,w1=(0,0) if max(d0,d1)<.15 else (min(254,max(0,int(np.ceil(d0*10)))),min(254,max(0,int(np.ceil(d1*10)))))
                    V.append((round((p[0]-cx)*20),round((p[1]-cy)*20),round((p[2]-h0)*20),w0|w1<<8))
        k=nm.get(i);kind=k[1] if k else None
        if not kind:
            near_=min((np.hypot(c.x-x,c.y-y) for x,y in ends),default=999);rr=U.minimum_rotated_rectangle;e=np.array(rr.exterior.coords);s_=sorted([np.hypot(*(e[1]-e[0])),np.hypot(*(e[2]-e[1]))]);kind='lift' if near_<26 and 40<U.area<420 and s_[1]/max(s_[0],1)>1.7 and s_[1]>11 else 'other'
        if n in ROOF:col=ROOF[n]
        else:
            q=U.buffer(-1.2);q=q if not q.is_empty else U;x0,y0,x1,y1=map(int,q.bounds);yy,xx=np.mgrid[max(0,y0):y1+1,max(0,x0):x1+1];ins=shapely.contains_xy(q,xx+.5,yy+.5);ins&=(yy<C.shape[1])&(xx<C.shape[2]);px=C[:,yy[ins],xx[ins]] if ins.any() else C[:,[min(int(c.y),C.shape[1]-1)],[min(int(c.x),C.shape[2]-1)]];lum=px.sum(0);o=lum>=np.percentile(lum,40);col=[int(v) for v in np.median(px[:,o],1)]   # the sunlit part of the roof
        e=dict(x=cx,y=cy,h=h0,c=col,f=cnt,k=kind)
        if k:
            e['n']=k[0];s=SAY[m].get(k[0],{'food':'Food and shelter','patrol':'' if k[0]=='Ski patrol' else 'Ski patrol','wc':''}[k[1]]);e['t']=s+'. ' if s else ''
            e['t']+=(src.split('|')[1].rstrip('.') if src[:4]=='hand' else SRC[src]);e['u']=round(float(zz.max())-z(c.x,c.y),1);used.add(i)
        if n in('The Nest','The Aerie'):e['w']=1
        if src=='guess' or src[:10]=='hand:guess':e['g']=2
        elif src[:4]=='hand' and src[5:9]!='scan':e['g']=1
        O.append(e);tot+=1
    # labels: one a building, main part only (the Summit has two)
    seen={}
    for e in O:
        if e.get('n') and e['n']!='Restrooms':
            if e['n'] in seen:
                a=seen[e['n']];lo=a if sum(map(sum,a['f']))<sum(map(sum,e['f'])) else e
                if lo is a:seen[e['n']]=e
                [lo.pop(q,None) for q in('n','t','u')]
            else:seen[e['n']]=e
    miss=[k for k in N.get(m,{}) if k[0]!='@' and k not in used and k[:5]!='hand:']
    v=np.array(V);assert abs(v[:,:2]).max()<32767 and v[:,2].min()>=0 and v[:,2].max()<65535,(v.min(0),v.max(0));bs=base64.b64encode(np.concatenate([v[:,0].astype('<i2').view('u1'),v[:,1].astype('<i2').view('u1'),v[:,2].astype('<u2').view('u1'),v[:,3].astype('<u2').view('u1')])).decode()
    import os,gzip
    os.makedirs('out',exist_ok=True);s=json.dumps(dict(v=bs,b=O,x=CLEAR.get(m,[])),separators=(',',':'),ensure_ascii=False);open(f'out/{m}-bld.json','w').write(s);from collections import Counter
    print(m,tot,'buildings',len(V),'corners',len(s)//1024,'KB, gz',len(gzip.compress(s.encode()))//1024,'KB',dict(Counter(e['k'] for e in O)),'named',[e['n'] for e in O if e.get('n')],'missing',miss)
if __name__=='__main__':
    for m in sys.argv[1:]:run(m)
