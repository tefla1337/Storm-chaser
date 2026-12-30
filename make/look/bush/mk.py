# bush jump at Copper: the snow its bushes hold, laid on the half-meter ground of square 1_4
import sys,json
from pil import *
OUT=sys.argv[1] if len(sys.argv)>1 else M
CX,CY=1325.7,3793.5
TXT="spruce bushes on an open slope of about 37°, about 30 ft to skier's right of the Sierra lift line and just below its fourth tower from the top. They catch snow until it stands up like a kicker, with the branches hanging out from under it: the lip about 5 ft over the slope, and a steep front that drops about 7 ft. The size and the branches are read off a photo. It takes a while to fill in, so with less snow we draw it smaller, by eye. Top about 11,915 ft"
def grid(x0,x1,y0,y1):
    return np.meshgrid(np.arange(x0,x1+.01,.5),np.arange(y0,y1+.01,.5))
# the lip: meters down the slope and to skier's right of (CX,CY), height over the slope, heading, tilt of the top, front, roundness: the photo's outline to about 5 dots of 1242 (pfit.py)
LIP=(-.85,.60,1.52,48,7,61,.25)
def lump(d,scale=1,wn=1.6,wf=2.1):
    s,c,h,hd,top,face,kr=LIP;a=np.radians(42);dn=np.array([np.sin(a),-np.cos(a)]);rt=np.array([-dn[1],dn[0]]);x,y=np.array([CX,CY])+s*dn+c*rt
    G=nd.gaussian_filter(z(GX,GY,area(d)),2);S=pillow(G,(x,y,h*scale,hd,top,face,wn*scale**.5,wf*scale**.5,kr),False);return G,np.maximum(0,S-G)
def put(d,**k):
    q=sq(1,4,d);n=(q.shape[0]-1)*4+1
    G,A=lump(d,**k)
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
    put('');put('copper-d17/',scale=.68)
    f=OUT+'local.json';t=open(f).read();J=json.loads(t);L0=[l for l in J['copper'] if l['n']=='Bush jump'][0]
    L0['b']='copper-bush.json';L0['s']=[1332.4,3792.2,1.5,3632.0,1326.0,3794.3];L0['t']=TXT;open(f,'w').write(json.dumps(J,ensure_ascii=False,separators=(',',':')))
