import pickle;from rope import *;from osmt import osm
from scipy.optimize import least_squares
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(2,1,figsize=(26,16))
for a,m,fs,H0 in((ax[0],'altabird',('NV_USFSR4_2_D23','USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019'),[6,42,30,27,30,14,14]),(ax[1],'jackson',('WY_NConverse_5_2020','WY_NConverse_3_2020'),[15,52,47,31,21,20,13])):
    B=Base(m);i0=[i for i,l in enumerate(D[m]['lifts']) if l[2]=='tram'][0];l=D[m]['lifts'][i0];q=line(l);W,P,_=osm(m);s,n=along(P,q);L=np.hypot(*np.diff(q,axis=0).T).sum();w=(abs(n)<12)&(s>0)&(s<L-2);T=np.r_[0,np.sort(s[w]),L];T=np.array([t for i,t in enumerate(T) if i==0 or t-T[i-1]>12 or t==L])
    T=np.where(T.round()==2031,2018.,T)   # OpenStreetMap has this tower 13 m up the hill of where its hits are
    if len(T)>len(H0):T=np.delete(T,-2)
    cum=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];X=lambda t:(np.interp(t,cum,q[:,0]),np.interp(t,cum,q[:,1]));gk=B(*X(T));H=np.array(H0[:len(T)],float)
    A=np.concatenate([np.load(f'one/{m}-{x}@Aerial Tram.npy') for x in fs]).astype(float);A=A[A[:,3]!=2];s2,n2=along(A[:,:2],q);sg=np.linspace(0,L,600);g=B(*X(sg));h=A[:,2]-np.interp(s2,sg,g)
    # cable hits: nothing else within 8 m under them
    cell=(s2/3).astype(int)*40+((n2+14)/2).astype(int);o=np.lexsort((h,cell));c,hh=cell[o],h[o];gap=np.r_[99,np.diff(hh)];gap[np.r_[True,c[1:]!=c[:-1]]]=99
    near=np.array([np.abs(t-T).min() for t in s2]);k=(h>24)&(np.abs(n2)>1)&(np.abs(n2)<8.5);
    run=np.zeros(len(h));cnt=np.zeros(cell.max()+1);np.add.at(cnt,cell[(h>3)&(h<h.max())],0);low_=np.zeros(cell.max()+1)
    k&=~((s2>200)&(s2<1150)&(near>12)&(h<40)) if m=='jackson' else ~((s2<1160)&(near>12)&(h<33));k&=near>8
    if m=='altabird':k|=(s2>2240)&(s2<2395)&(h>13)&(n2<-1)&(n2>-6)&(near>4)
    else:k|=((s2>3440)&(s2<3585)&(h>13)&(np.abs(n2)>2)&(near>4))|((s2>95)&(s2<140)&(h>25)&(np.abs(n2)<8))
    _,u=np.unique(np.c_[np.round(s2[k]/3),np.round(h[k])],axis=0,return_index=True);S,Z=s2[k][u],A[k,2][u]
    ns=len(T)-1;y0=gk+H
    def rope(p,t):
        y,c=p[:ns+1],np.exp(p[ns+1:]);i=np.clip(np.searchsorted(T,t,'right')-1,0,ns-1);LL=np.diff(T)[i];v=(t-T[i])/LL;return y[i]*(1-v)+y[i+1]*v-LL**2/(2*c[i])*v*(1-v)
    r=least_squares(lambda p:np.r_[(rope(p,S)-Z)/1.,(p[:ns+1]-y0)/6.,(p[ns+1:]-np.log(4000))/.25],np.r_[y0,np.full(ns,np.log(4000))],loss='soft_l1');p=r.x;e=rope(p,S)-Z;print(m,'towers',T.round(),'heights',(p[:ns+1]-gk).round(1),'R',np.exp(p[ns+1:]).round(),'hits',len(S),'miss mid/90',np.percentile(abs(e),[50,90]).round(2),'min over ground',(rope(p,sg)-g)[20:-20].min().round(1),'max',(rope(p,sg)-g).max().round(1))
    pickle.dump(dict(name=l[0],T=T,y=p[:ns+1],R=np.exp(p[ns+1:]),xy=np.array(X(T)).T),open(f'fit/tram-{m}.pkl','wb'));a.scatter(s2[h>12],h[h>12],s=1);a.scatter(S,Z-np.interp(S,sg,g),s=4,c='g');a.plot(sg,rope(p,sg)-g,'r');a.set_ylim(0,150);a.grid()
plt.tight_layout();plt.savefig('png/tram2.png',dpi=45)
