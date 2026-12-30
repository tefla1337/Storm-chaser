# bush jump at Copper: the snow its bushes hold, laid on the half-meter ground of square 1_4
import sys,json
from pil import *
OUT=sys.argv[1] if len(sys.argv)>1 else M
CX,CY=1325.7,3793.5
TXT="bushes on an open 35° slope, about 30 ft to skier's right of the Sierra lift line and just below its fourth tower from the top. They catch snow until it stands up like a kicker: a flat top about 6 ft over the slope and a steep front that drops about 10 ft. That size is read off a photo. It takes a while to fill in, so with less snow we draw it smaller, by eye. Top about 11,910 ft"
def grid(x0,x1,y0,y1):
    return np.meshgrid(np.arange(x0,x1+.01,.5),np.arange(y0,y1+.01,.5))
def lump(d,h,wn=1.5,wf=2.0,hd=42,top=1,face=64,kr=.3):
    import pil
    H_=area(d);G=z(GX,GY,H_);S=pillow(nd.gaussian_filter(G,2),(CX,CY,h,hd,top,face,wn,wf,kr),True)
    A=np.maximum(0,S-nd.gaussian_filter(G,2));return G,A
def put(d,h,**k):
    q=sq(1,4,d);n=(q.shape[0]-1)*4+1
    G,A=lump(d,h,**k)
    a=np.full((n,n),128,'u1');X,Y=np.meshgrid(768+np.arange(n)/2,3072+np.arange(n)/2)
    k0=(X>=gx[0])&(X<=gx[-1])&(Y>=gy[0])&(Y<=gy[-1])
    v=nd.map_coordinates(A,[(Y[k0]-gy[0])*4,(X[k0]-gx[0])*4],order=1);a[k0]=np.clip(np.rint(v/.05)+128,0,255)
    f=OUT+d+'copper-t1_4-fine.webp';Image.fromarray(np.dstack([a]*3)).save(f,lossless=True,quality=100,method=6)
    s=np.full((48,48),'4');ys,xs=np.nonzero(a!=128)
    for j in range(ys.min()//32,ys.max()//32+1):
        for i in range(xs.min()//32,xs.max()//32+1):s[j,i]='1'
    F=json.load(open(OUT+d+'copper-fine.json'));sh=F.pop('sharp',{});sh['1_4']=[int(k) for k in np.nonzero(s.ravel()=='1')[0]];F['1_4']=''.join(s.ravel());F=dict(sorted(F.items()));F['sharp']=sh;json.dump(F,open(OUT+d+'copper-fine.json','w'),separators=(',',':'))
    print(d or 'average','highest %.2f m'%(.05*(int(a.max())-128)),'touches x %g-%g y %g-%g'%(768+xs.min()/2,768+xs.max()/2,3072+ys.min()/2,3072+ys.max()/2),(s=='1').sum(),'blocks',__import__('os').path.getsize(f),'bytes')
if __name__=='__main__':
    put('',2.1);put('copper-d17/',1.35,wn=1.25,wf=1.6)
    # twigs: along the fall line (down +), to skier's right, height in meters (the page sets their feet 0.3 m under an average winter's snow, 0.2 m on Dec 24)
    a=np.radians(42);dn=np.array([np.sin(a),-np.cos(a)]);rt=np.array([-dn[1],dn[0]])
    TW=[(-.35,1.2,.66),(-.62,1.05,.6),(-.05,1.35,.5),(-.85,1.3,.5),(-.45,1.55,.5),(-.7,1.6,.42),(-2.0,1.0,.62),(-2.3,1.2,.58),(-1.75,1.25,.5),(-2.1,1.5,.5),(-1.5,.0,.6),(-2.4,-.4,.55),(.45,1.1,.4),(-1.2,1.6,.4)]
    B=[[*(round(float(v),1) for v in np.array([CX,CY])+s*dn+c*rt),h] for s,c,h in TW]
    f=OUT+'local.json';t=open(f).read();J=json.loads(t);L0=[l for l in J['copper'] if l['n']=='Bush jump'][0]
    L0['b']=B;L0['s']=[1338.5,3791,2.6];L0['t']=TXT;open(f,'w').write(json.dumps(J,ensure_ascii=False,separators=(',',':')))
