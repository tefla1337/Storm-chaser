import json,re,numpy as np
from scipy import ndimage as nd
MAPS=__import__('os').path.abspath(__file__+'/../../..')+'/maps/';D=json.load(open(MAPS+'data.json'))
def heights(m):
    R=D[m];b=np.fromfile(MAPS+m+'-h.bin','u1');n=R['nx']*R['ny'];c=b[:n].astype(int)|(b[n:].astype(int)<<8);v=((c>>1)^-(c&1)).reshape(R['ny'],R['nx']);v=np.cumsum(np.cumsum(v,0),1)&65535;return R['lo']+v*R['q'],R
class Base:
    def __init__(s,m):s.h,s.R=heights(m)
    def __call__(s,x,z):R=s.R;sc=np.ndim(x)==0;x,z=np.atleast_1d(x),np.atleast_1d(z);i=np.clip(np.asarray(x)/R['cs']-.5,0,R['nx']-1.001);j=np.clip(np.asarray(z)/R['cs']-.5,0,R['ny']-1.001);v=nd.map_coordinates(s.h,[j,i],order=1);return float(v[0]) if sc else v
def line(l):return np.array([float(v) for v in re.findall(r'-?[\d.]+',l[1])]).reshape(-1,2)
low=lambda l:re.search(r'surface|carpet|rope.?tow|magic',l[2]+' '+l[0],re.I)
def page(l,B):   # the live page's own way: a tight rope over the ground. returns V rows (x,ground,z,d), rope height at each, supports
    q=line(l);V=[];d=0;t=l[2];up=(18 if re.search('tram',t,re.I) else 12) if re.search('tram|gondola',t,re.I) else 5 if re.search('bar|platter',t,re.I) else 9
    for i in range(len(q)-1):
        L=np.hypot(*(q[i+1]-q[i]));n=max(1,int(np.ceil(L/12)))
        for j in range(1 if i else 0,n+1):p=q[i]+(q[i+1]-q[i])*j/n;V.append([p[0],0,p[1],d+L*j/n])
        d+=L
    V=np.array(V);V[:,1]=B(V[:,0],V[:,2]);y=V[:,1]+np.minimum(up,3+np.minimum(V[:,3],d-V[:,3])*.25);K=[]
    for v,Y in zip(V,y):
        while len(K)>1:
            a,b=K[-2],K[-1]
            if (b[1]-a[1])*(v[3]-a[3])<=(Y-a[1])*(b[3]-a[3]):K.pop()
            else:break
        K.append([v[0],Y,v[2],v[3],v[1]])
    K=np.array(K);s=V[:,3];c=np.clip(np.searchsorted(K[:,3],s,'left')-1,0,len(K)-2);a,b=K[c],K[c+1];L=b[:,3]-a[:,3];u=(s-a[:,3])/L;return V,a[:,1]+(b[:,1]-a[:,1])*u-np.minimum(4,L*.018)*4*u*(1-u),K
def along(P,q):   # distance along a line and off to its side
    o=np.full(len(P),1e9);s=np.zeros(len(P));n=np.zeros(len(P));d=0
    for a,b in zip(q,q[1:]):
        v=b-a;L=np.hypot(*v);u=v/L;w=(P-a)@u;t=np.clip(w,0,L);r=P-a-t[:,None]*u;e=np.hypot(*r.T);k=e<o;o[k]=e[k];s[k]=d+t[k];n[k]=((P-a)@np.array([-u[1],u[0]]))[k];d+=L
    return s,n
