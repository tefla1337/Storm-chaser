# prep.py : the ground, the snow and the 3D rock of the square, read back from our own files
import numpy as np,rasterio,json,gzip
from PIL import Image
from scipy.ndimage import map_coordinates as mc,gaussian_filter
X0,X1,Y0,Y1=5800,6000,1950,2150;TX,TY=5376,1536
def bare():
    a=rasterio.open('/mnt/project-files/sharper-terrain/bare-ground/altabird-7_2.tif').read(1)*.01+2867.  # pixel k's middle is at .25+.5k
    g=np.arange(401)*.5;x,y=np.meshgrid(X0-TX+g,Y0-TY+g);return mc(a,[(y-.25)*2,(x-.25)*2],order=1).astype('f4')
def snow(d=''):
    p='db/live/'+(d+'_' if d else '')
    T=[t for t in json.load(open(p+'altabird-tiles.json'))['t'] if t[:2]==[7,2]][0];q=np.array(Image.open(p+'altabird-t7_2-h.png').convert('RGB')).astype('f4');h=T[4]+(q[...,0]*256+q[...,1])*.02
    n=(h.shape[1]-1)*4+1;k=(h.shape[0]-1)*4+1;g=mc(h,np.meshgrid(np.arange(k)/4,np.arange(n)/4,indexing='ij'),order=1);f=np.array(Image.open(p+'altabird-t7_2-fine.webp').convert('RGB')).astype('f4')[...,0];assert f.shape==g.shape,(f.shape,g.shape);g=g+(f-128)*.05
    j,i=(Y0-TY)*2,(X0-TX)*2;return g[j:j+401,i:i+401].astype('f4')
def cliff():
    B=np.frombuffer(gzip.open('db/live/altabird-t7_2-cliff.bin').read(),'u1');hl=int.from_bytes(B[:4].tobytes(),'little');hd=json.loads(B[4:4+hl].tobytes());n,f=hd['n'],hd['f'];o=4+hl+((hd['w']*hd['h']+7)//8)*2;P=np.zeros((n,3))
    for a in range(3):
        z=B[o:o+n].astype('i8')|B[o+n:o+2*n].astype('i8')<<8|B[o+2*n:o+3*n].astype('i8')<<16;P[:,a]=np.cumsum((z>>1)^-(z&1));o+=3*n
    col=[];
    for _ in range(8):col.append(np.cumsum(B[o:o+n].astype('i8'))&255);o+=n
    m=3*f;v=B[o:o+m].astype('i8')|B[o+m:o+2*m].astype('i8')<<8|B[o+2*m:o+3*m].astype('i8')<<16;I=np.zeros(m,'i8');hi=0
    for i in range(m):
        I[i]=hi-v[i]
        if I[i]>=hi:hi=I[i]+1
    lo=np.array(hd['lo']);Q=P*hd['st']
    return hd,Q,lo,I.reshape(-1,3),col   # columns of P as stored
if __name__=='__main__':
    b=bare();s=snow();s35=snow('altabird-d35');print('bare',b.min(),b.max(),'snow depth',np.percentile(s-b,[1,10,25,50,75,90,99]).round(2),'d35',np.percentile(s35-b,[1,25,50,75,99]).round(2))
    hd,Q,lo,I,col=cliff();print(hd,Q.min(0),Q.max(0),lo);np.savez('db/cliff.npz',Q=Q,lo=lo,I=I,col=np.array(col))
    at=lambda A,x,y:mc(A,[(np.atleast_1d(y)-Y0)*2,(np.atleast_1d(x)-X0)*2],order=1)
    x,y=5900.8,2046.3;print('spot bare',at(b,x,y),'snow',at(s,x,y))
    # drop within 20 ft (6.1 m) in every direction
    for A,n in((b,'bare'),(s,'65'),(s35,'35')):
        o=[]
        for hx in range(0,360,10):
            a=np.radians(hx);r=np.arange(0,16,.5);z=at(A,x+np.sin(a)*r,y-np.cos(a)*r);o.append((hx,round(float((z[0]-z[r<=6.1]).max())*3.281),round(float((z[0]-z[r<=12]).max())*3.281)))
        print(n,sorted(o,key=lambda q:-q[1])[:7])
