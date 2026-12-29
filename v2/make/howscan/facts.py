# facts.py : every count the Diving Board cards quote, from the files the scene is made of
import json,re,numpy as np
from numpy.linalg import norm
from prep import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
FT=3.28084;SP=np.array([5900.8,2046.3]);b=bare();s=snow();s35=snow('altabird-d35');at=lambda A,x,y:mc(A,[(np.atleast_1d(y)-Y0)*2,(np.atleast_1d(x)-X0)*2],order=1,mode='nearest')
A,B=np.load('db/UA.npy'),np.load('db/UB.npy')
print('2018: returns',len(A),'pulses',int((A[:,4]==1).sum()),'a m2 %.2f'%((A[:,4]==1).sum()/4e4),'ground',int((A[:,3]==2).sum()),'a m2 %.2f'%((A[:,3]==2).sum()/4e4),'share %.3f'%(A[:,3]==2).mean(),'not ground',int((A[:,3]!=2).sum()),'from pulses with more than one %.3f'%(A[:,5]>1).mean(),'seconds %.2f'%np.ptp(A[:,7]),'lines',np.unique(A[:,8]));print('2023: returns',len(B),'pulses a m2 %.1f'%((B[:,4]==1).sum()/4e4),'lines',len(np.unique(B[:,8])))
print('heights: first map',int(200/5+1)**2,'now',b.size)
print('snow, inches: 25th, middle, 75th',np.percentile((s-b)*39.37,[25,50,75]).round(),'at the lip',at(s-b,*SP)*39.37)
r=np.arange(0,16,.5)
for n,Q in(('bare',b),('Feb 1',s),('Dec 24',s35)):
    o=[]
    for h in range(0,360,10):a=np.radians(h);z=at(Q,SP[0]+np.sin(a)*r,SP[1]-np.cos(a)*r);o.append((round(float((z[0]-z[r<=6.1]).max())*FT,1),round(float((z[0]-z[r<=12.2]).max())*FT,1),h))
    print('drop in 20 ft, in 40 ft, heading',n,sorted(o,reverse=True)[:4])
q=np.array(Image.open('db/first-h.png')).astype('f4');v=(q[...,0]*256+q[...,1])*.018+2351;yy,xx=np.mgrid[0:401,0:401]*.5;z=mc(v,[(yy+Y0)/5-.5,(xx+X0)/5-.5],order=1);d=np.abs(z-b)*FT;print('first map against today: middle %.2f ft, 9 in 10 within %.1f'%(np.median(d),np.percentile(d,90)))
k=np.arange(-12,13);dy,dx=np.meshgrid(k,k,indexing='ij');low=nd.minimum_filter(b,footprint=np.hypot(dx,dy)*.5<=6.1);D=(b-low)*FT>=20;l,n=nd.label(D);sz=np.bincount(l.ravel())[1:]*.25;print('falls 20 ft in 20: acres %.2f'%(D.sum()*.25/4046.86),'pieces over 10 m2',int((sz>10).sum()))
P=lambda t:np.array([(float(x),float(y)) for x,y in re.findall(r'(-?[\d.]+) (-?[\d.]+)',t)]);L={v:P([l for l in json.load(open(f'db/{v}/data.json'))['altabird']['lifts'] if 'Supreme' in l[0]][0][1]) for v in('f2c6728b','f2172add')}
def off(Q,L):
    o=np.full(len(Q),1e9)
    for p,q in zip(L,L[1:]):v=q-p;t=np.clip(((Q-p)@v)/(v@v),0,1);o=np.minimum(o,norm(Q-p-t[:,None]*v,axis=1))
    return o
def along(L,n=2000):c=np.r_[0,np.cumsum(norm(np.diff(L,axis=0),axis=1))];t=np.linspace(0,c[-1],n);return np.c_[np.interp(t,c,L[:,0]),np.interp(t,c,L[:,1])]
o,n=L['f2c6728b'],L['f2172add'];d=off(along(o),n);print('old lift line: worst %.0f ft, mean %.0f ft, at the jump %.0f ft; bend at'%(d.max()*FT,d.mean()*FT,off(SP[None],o)[0]*FT),'now %.2f of the way'%(norm(n[1]-n[0])/norm(np.diff(n,axis=0),axis=1).sum()),'jump to the new line %.2f m'%off(SP[None],n)[0])
for v in('f2c6728b','a4031150','d20c6b03','f2172add'):
    T=np.fromfile(f'db/{v}/trees.bin','<u2').reshape(-1,3)/10.;i=(T[:,0]>5800)&(T[:,0]<6000)&(T[:,1]>1950)&(T[:,1]<2150);c=T[off(T[:,:2],n)<3.048];w=T[i&(off(T[:,:2],n)<4)];print(v,'trees on the map',len(T),'here',int(i.sum()),'on the ropes, whole lift',len(c),'tallest %.0f ft'%(c[:,2].max()*FT),'here within 4 m',len(w),'tallest %.0f'%(w[:,2].max()*FT if len(w) else 0),'middle height here %.0f, tallest %.0f'%(np.median(T[i,2])*FT,T[i,2].max()*FT),'in the old line\'s strip',int((i&(off(T[:,:2],o)<9)).sum()))
T=np.load('db/t-f2172add.npy');c=norm(T[:,:2]-SP,axis=1);print('trees nearest the lip: ft away, ft tall',[(round(c[i]*FT),round(T[i,2]*FT)) for i in np.argsort(c)[:7]])
z=np.load('db/cliff.npz');Q,lo=z['Q'],z['lo'];V=np.c_[Q[:,0]+lo[0],Q[:,1]+lo[2],Q[:,2]+lo[1]][z['I']];m=V.mean(1);V=V[(m[:,0]>X0)&(m[:,0]<X1)&(m[:,1]>Y0)&(m[:,1]<Y1)];X=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);a=norm(X,axis=1)/2;V,X,a=V[a>1e-6],X[a>1e-6],a[a>1e-6];u=-X[:,2]/2/a;u*=np.sign((u*a).sum())
print('rock faces',len(V),'m2 %.0f, acres %.2f'%(a.sum(),a.sum()/4046.86),'overhanging %.3f'%(a[u<0].sum()/a.sum()),'steeper than 75 degrees %.3f'%(a[np.abs(u)<np.cos(np.radians(75))].sum()/a.sum()))
T=np.fromfile('db/f2172add/trees.bin','<u2').reshape(-1,3)/10.;a,q=np.array([4802,1492.]),np.array([6154,2156.])-[4802,1492];t=(T[:,:2]-a)@q/(q@q);print('trees within 30 ft of the line Supreme has had since 2025:',int(((t>0)&(t<1)&(off(T[:,:2],np.array([a,a+q]))*FT<30)).sum()))
