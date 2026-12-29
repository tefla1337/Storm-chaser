# the Sierra scene for the "how a map is made" story: points in the order the plane measured them, three grounds, trees, pictures. export.py OUTDIR
import os,sys;os.environ['MAPS']='maps/';os.environ['WORK']='work/'
from common import *
import rasterio,gzip
from scipy.ndimage import map_coordinates as mc,gaussian_filter
from stitch import cut
OUT=sys.argv[1]+'/';os.makedirs(OUT,exist_ok=True);X0,X1,Y0,Y1=1120,1760,3320,3960;ZB=3440.;rng=np.random.default_rng(5)
# bare ground, half a metre
B='/mnt/project-files/sharper-terrain/bare-ground/';G=np.full((1282,1282),np.nan,'f4')
for i in(1,2):
    for j in(4,5):
        with rasterio.open(f'{B}copper-{i}_{j}.tif') as r:
            a=r.read(1).astype('f4')*.01+{(1,4):3449,(2,4):3394,(1,5):3539,(2,5):3524}[i,j]
        for yy in range(1282):
            y=Y0*2+yy-j*1536
            if not 0<=y<a.shape[0]:continue
            x=X0*2+np.arange(1282)-i*1536;o=(x>=0)&(x<a.shape[1]);G[yy,o]=a[y,x[o]]
print('bare',np.nanmin(G),np.nanmax(G),np.isnan(G).mean())
if np.nanmax(G)<2500:sys.exit('units?')
G=np.where(np.isnan(G),np.nanmean(G),G)
S=np.array(heights('copper')[Y0*2:Y1*2+2,X0*2:X1*2+2]);print('snow depth m',np.percentile(S-G,[1,25,50,75,99]).round(2))
D10=np.load('dem10.npy')
g=np.arange(321)*2.;gx,gy=np.meshgrid(g,g);at=lambda A,k:mc(A,[gy*k,gx*k],order=1,mode='nearest')
b2,s2=at(G,2),at(S,2);d2=mc(D10,[gy/10,gx/10],order=1,mode='nearest');print('10 m map against the laser ground, m: median off %.2f, 9 in 10 within %.2f'%(np.median(np.abs(d2-b2)),np.percentile(np.abs(d2-b2),90)))
# wide winter ground every 20 m
Z=heights('copper');WX,WY=233,292;wx,wy=np.meshgrid(np.arange(WX)*20.,np.arange(WY)*20.);iy=np.clip((wy*2).astype(int),0,Z.shape[0]-1);ix=np.clip((wx*2).astype(int),0,Z.shape[1]-1);w=np.array(Z)[iy,ix]
H5=np.array(Image.open(MAPS+'copper-h.png').convert('RGB')).astype('f4');print('wide',H5.shape,np.isnan(w).mean(),np.nanmin(w),np.nanmax(w))
np.save('wide_h.npy',w)
# points
A=np.load('sierra.npy');u,v,z=A[:,0]-X0,A[:,1]-Y0,A[:,2];h=z-mc(G,[v*2,u*2],order=1,mode='nearest')
o=(h>-1.5)&(h<45);print('dropped as noise',(~o).sum());bx,by=1326.6-X0,3794-Y0;r=np.hypot(u-bx,v-by)
keep=o&(rng.random(len(u))<np.where(r<45,1,np.clip(.38-.21*(r-45)/330,.17,.38)));A,u,v,z,h,r=[q[keep] for q in(A,u,v,z,h,r)]
L=A[:,8];t=np.where(L==904,A[:,7]-157397491.1210272,7.46+A[:,7]-157398068.123621);T=t.max();print('kept',len(u),'time',T)
k=(A[:,3]==2)*1+(A[:,5]>1)*2+(A[:,4]==1)*4+(L==905)*8
o=np.argsort(t,kind='stable');q=lambda a,s:np.clip(np.round(a[o]*s),0,65535).astype('<u2')
def pack(ch):   # each channel by itself, as steps from one value to the next, low bytes then high bytes: that is what gzip can squeeze
    out=[]
    for c in ch:
        if c.dtype==np.uint8:out.append(np.diff(c,prepend=np.uint8(0)).astype('u1').tobytes());continue
        dl=np.diff(c.astype('<i4'),prepend=0).astype('<i2').view('<u2');out+=[(dl&255).astype('u1').tobytes(),(dl>>8).astype('u1').tobytes()]
    return b''.join(out)
P=pack([q(u,100),q(v,100),q(z-ZB,100),q(t,65535/T),np.clip(np.round(h[o]*10),0,255).astype('u1'),k[o].astype('u1')])
def grid(a,n,s=50):   # rows as steps, so slopes cost little
    c=np.clip(np.round((a-ZB)*s),0,65535).astype('i4');return pack([c.ravel().astype('<u2')])
# trees: all in the box, and those the skier could see beyond it
TR=trees('copper');inb=(TR[:,0]>=X0)&(TR[:,0]<X1)&(TR[:,1]>=Y0)&(TR[:,1]<Y1);cx,cy=1322,3794;dx,dy=TR[:,0]-cx,TR[:,1]-cy;d=np.hypot(dx,dy);az=np.degrees(np.arctan2(dx,-dy))
far=~inb&(d<1900)&(az>-22)&(az<104);far&=rng.random(len(TR))<np.clip(1.25-d/1700,.25,1);print('trees in box',inb.sum(),'beyond',far.sum(),'tallest ft',TR[inb,2].max()*3.281)
nb=int(inb.sum());tt=np.r_[TR[inb][np.argsort(-TR[inb,2],kind='stable')],TR[far]];tt=np.r_[tt[:nb][np.argsort((tt[:nb,0]//8)*1e5+tt[:nb,1])],tt[nb:][np.argsort((tt[nb:,0]//8)*1e5+tt[nb:,1])]]
Tb=pack([np.round(tt[:,0]*10).astype('<u2'),np.round(tt[:,1]*10).astype('<u2'),np.clip(np.round(tt[:,2]*5),0,255).astype('u1')])
W=np.where(np.isfinite(w)&(w>1000),w,0);wq=np.clip(np.round(W*10),0,65535).astype('<u2');Wb=pack([wq.ravel()])
head=json.dumps(dict(n=len(u),T=round(float(T),2),t1=round(7.46/float(T),4),box=[X0,X1,Y0,Y1],zb=ZB,g=321,trees=len(tt),near=nb,wide=[WX,WY,20],sizes=[len(P),0]),separators=(',',':')).encode()
raw=len(head).to_bytes(4,'little')+head+P+grid(d2,321)+grid(b2,321)+grid(s2,321)+Tb+Wb
z_=gzip.compress(raw,9);open(OUT+'sierra.bin','wb').write(z_);print('raw',len(raw),'packed',len(z_))
# pictures: hillshade of the bare ground, the summer photo, the winter picture, the wide winter picture
gy_,gx_=np.gradient(G,.5);sh=np.clip((.55*gx_*-1*-1*.6+.55*gy_*.6+.86)/np.sqrt(1+gx_**2+gy_**2),0,1.2);cv=G-gaussian_filter(G,6);sh=np.clip(sh*.9+np.clip(cv*.35,-.18,.18),0,1.15)
base=np.array([198,170,146.]);Image.fromarray(np.clip(base*(.28+.86*sh[...,None]),0,255).astype('u1')[:1280,:1280]).save(OUT+'sierra-bare.webp',quality=78,method=6)
N=np.load('naip.npy')[:3].transpose(1,2,0).astype('f4');Image.fromarray(np.clip(N*1.12+4,0,255).astype('u1')).save(OUT+'sierra-photo.webp',quality=70,method=6)
Image.fromarray(cut(X0,X1,Y0,Y1)).save(OUT+'sierra-snow.webp',quality=74,method=6)
I=Image.open(MAPS+'copper-lit-10.webp').convert('RGB').resize((1165,1460));I.save(OUT+'sierra-wide.webp',quality=70,method=6)
[print(f,os.path.getsize(OUT+f)) for f in sorted(os.listdir(OUT))]
