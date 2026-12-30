# branches and snow caps of the bush jump: python3 branches.py PHOTO (Aybars's own, not in this repository). Writes maps/copper-bush.json
# Every shoot is put where the photo is dark, on round bushes that stick out of the snow; the side the photo can't see is filled the same way, by eye
import sys,json,base64
from pil import *
from fit import cam
import mk
G_,A_=mk.lump('');G0=z(GX,GY)
S=G0+nd.map_coordinates(A_[::2,::2],[(GY-gy[0])*2,(GX-gx[0])*2],order=1,mode='nearest')   # what the half-meter picture keeps
c=cam(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fit.npy')))
o,R,U,F,f=c;UP=np.array([0,0,1.]);rg=np.random.default_rng(7)
PH=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float);lum=PH@[.3,.59,.11]
sn=lambda x,y:nd.map_coordinates(S,[np.atleast_1d((np.asarray(y)-gy[0])*4),np.atleast_1d((np.asarray(x)-gx[0])*4)],order=1,mode='nearest')
def ray(u,v):
    D=F+(u-621)/f*R-(v-807.5)/f*U;return D
def un(u,v):
    D=ray(u,v);r=np.arange(5,30,.02);X=o[None]+D[None]*r[:,None];k=X[:,2]<sn(X[:,0],X[:,1]);return X[np.argmax(k)],r[np.argmax(k)]
K=.348   # spots below were read off a piece of the photo, 1500 dots wide, that starts at (0, 533)
def q(x,y):return x*K,532.95+y*K
fh=np.array([F[0],F[1],0]);fh/=np.linalg.norm(fh)   # away from the camera, level
# clump: middle in the photo, half width and half height (crop pixels), half depth in m, how far its middle stands out of the snow toward the camera (m)
CL=[('R top',728,335,118,108,.30,.02,150),('R skirt',800,562,235,112,.38,.10,300),('L skirt',200,508,235,72,.40,.12,290),('L poke',110,395,125,62,.18,.24,80),('L poke2',300,440,120,50,.16,.22,36),('tip A',98,215,30,75,.10,-.1,14),('tip B',345,215,75,75,.16,-.1,22),('low 1',505,700,50,42,.14,.02,26),('low 2',800,900,42,28,.12,.0,12),('low 3',1025,885,85,30,.16,.0,24),('mid',445,475,55,50,.16,.04,26),('R edge',955,560,75,45,.2,.10,46)]
SH=[];A0=[]
def shoot(P,d,L,ao,t):SH.append([*P,*(d/np.linalg.norm(d)),L,ao,t])
def nz(s):return rg.normal(0,s,3)
CE={}
for n,x,y,rx,ry,dp,out,N in CL:
    N=int(N*1.7)
    u,v=q(x,y);X,r=un(u,v)
    if r>16 or n.startswith('tip'):r=CE['R top'][1]+.35;X=o+ray(u,v)*r
    C=X-fh*out+fh*dp*.35;px=r/f;a,b=rx*K*px,ry*K*px;CE[n]=(C,r)
    m=0;tr=0
    while m<N and tr<N*60:
        tr+=1;front=m<N*.72
        th=rg.uniform(0,6.283);q_=np.sqrt(rg.uniform(.02,1));e1,e2=q_*np.cos(th),q_*np.sin(th);uu,vv=u+e1*rx*K,v+e2*ry*K
        if front:
            iu,iv=int(uu),int(vv)
            if iu>0 and lum[iv-1:iv+2,iu-1:iu+2].mean()>(118 if 'tip' in n else 122):continue
        w=np.sqrt(max(0,1-q_*q_))*rg.uniform(.35,1)*(-1 if front else 1)
        P=C+R*e1*a-U*e2*b+fh*w*dp
        g=float(sn(P[0],P[1])[0])
        if P[2]<g-.02:P[2]=g+rg.uniform(-.02,.05)
        d=R*e1*1.0-U*e2*.55+fh*w*1.0+UP*(.10 if 'skirt' not in n else -.12)+nz(.38)+UP*.15*rg.uniform(-1,1)
        L=rg.uniform(.08,.165)*(1.2 if 'skirt' in n else 1);ao=np.clip(.22+.88*np.sqrt(q_*q_+w*w)*(1-.35*max(0,e2)),.25,1)
        d/=np.linalg.norm(d);shoot(P-d*L*.55,d,L,ao,rg.uniform());m+=1
# the leader on the left tip: a bare stick with a few shoots at its foot
u,v=q(105,290);r=CE['R top'][1]+.35;B_=o+ray(u,v)*r;shoot(B_,UP+R*.03,.46,1,2.)
# the side away from the photo and over the top: loose shoots, fewer
dn=np.array([np.sin(np.radians(42)),-np.cos(np.radians(42)),0]);
PD=[] # snow caps: middle x,y,z, half sizes along R, up, away; turn is the camera's heading
def pad(n,x,y,rx,ry,dp,out,N=None):
    u,v=q(x,y);X,r=un(u,v)
    if N:r=CE[N][1]-.03;X=o+ray(u,v)*r
    px=r/f;PD.append([*(X-fh*out),rx*K*px,ry*K*px,dp,rg.uniform()])
pad('R cap',850,448,140,55,.24,.10);pad('R cap2',700,505,60,48,.16,.12);pad('R cap3',940,500,70,45,.18,.08);pad('R cap4',770,440,80,40,.2,.12)
pad('L cap',235,408,175,82,.30,.10);pad('L cap2',70,440,90,60,.24,.10);pad('L cap3',330,450,75,50,.2,.10);pad('L cap4',150,330,120,60,.25,.02)
for x,y,rx,ry in [(668,312,34,17),(735,300,30,13),(700,395,30,13),(790,330,25,11)]:pad('s',x,y,rx,ry,.07,.0,'R top')
for x,y,rx,ry in [(735,545,30,12),(650,550,26,13),(820,585,24,10)]:pad('s',x,y,rx,ry,.06,.0,'R skirt')
for k in range(34):   # crumbs of snow caught in the branches
    n,x0,y0,a0,b0=[('R top',728,335,95,85),('R skirt',805,560,185,75),('L skirt',205,505,185,42),('L poke',110,390,95,36)][k%4];th=rg.uniform(0,6.283);q_=np.sqrt(rg.uniform(0,1));pad('c',x0+a0*q_*np.cos(th),y0+b0*q_*np.sin(th),rg.uniform(12,27),rg.uniform(6,12),rg.uniform(.03,.06),0,n)
pad('low',500,668,48,26,.12,.05);pad('low',985,850,50,34,.14,.04);pad('low',1070,852,48,34,.14,.04)
AN=CE['R skirt'][0].copy();AN[2]=float(sn(AN[0],AN[1])[0])
s=np.array(SH);s[:,:3]-=AN;P=np.array(PD);P[:,:3]-=AN
# map axes: x, height, y
sw=lambda a:a[:,[0,2,1]]
Sx=np.c_[sw(s[:,:3])*1000,sw(s[:,3:6])*1000,s[:,6]*1000,s[:,7]*1000,s[:,8]*1000];Px=np.c_[sw(P[:,:3])*1000,P[:,3:6]*1000,P[:,6]*1000]
print(len(s),'shoots',len(P),'caps; anchor',AN.round(2),{k:(v[0]-AN).round(2).tolist() for k,v in CE.items()});print('extent',np.abs(Sx[:,:3]).max(0))
b64=lambda a:base64.b64encode(np.rint(a).astype('<i2').tobytes()).decode()
J=dict(a=[round(float(AN[0]),2),round(float(AN[1]),2)],r=1.8,h=round(float(np.degrees(np.arctan2(R[1],R[0]))),1),s=b64(Sx),p=b64(Px))
open(M+'copper-bush.json','w').write(json.dumps(J,separators=(',',':')));print(os.path.getsize(M+'copper-bush.json'),'bytes',J['h'])
