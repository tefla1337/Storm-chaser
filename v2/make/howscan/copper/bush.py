import os;os.environ['MAPS']='maps/';os.environ['WORK']='work/'
from common import *
import rasterio
A=np.load('sierra.npy');Z=heights('copper');G=rasterio.open('/mnt/project-files/sharper-terrain/bare-ground/copper-1_4.tif').read(1)*.01+3449
bg=lambda x,y:G[int((y-3072)*2),int((x-768)*2)];sn=lambda x,y:Z[int(y*2),int(x*2)]
bx,by=1326.6,3794
B=A[(np.hypot(A[:,0]-bx,A[:,1]-by)<6)&(A[:,3]==2)];M=np.c_[B[:,0]-bx,B[:,1]-by,np.ones(len(B))];c=np.linalg.lstsq(M,B[:,2],rcond=None)[0];s=np.hypot(*c[:2]);dn=-c[:2]/s
print('slope',np.degrees(np.arctan(s)),'downhill dir (x,y south)',dn,'compass',np.degrees(np.arctan2(dn[0],-dn[1])))
d=(A[:,:2]-[bx,by])@dn;e=(A[:,:2]-[bx,by])@[-dn[1],dn[0]]
o=(np.abs(d)<9)&(np.abs(e)<1.3);g=A[o&(A[:,3]==2)];z0=bg(bx,by)
r=lambda q:(q[:,2]-z0)
print('ground',[[round(float(a),2),round(float(b),2)] for a,b in sorted(zip(d[o&(A[:,3]==2)],r(g)))])
v=o&(A[:,3]!=2);v=(np.hypot(A[:,0]-bx,A[:,1]-by)<2)&(A[:,3]!=2)
print('bush',v.sum(),[[round(float(a),2),round(float(b),2)] for a,b in sorted(zip(d[v],r(A[v])))])
L=np.arange(-9,9.1,1);print('snow',[[float(l),round(float(sn(*(np.array([bx,by])+dn*l))-z0),2)] for l in L]);print('bare',[[float(l),round(float(bg(*(np.array([bx,by])+dn*l))-z0),2)] for l in L])
for n,f in(('d17','copper-d17/'),):
    from PIL import Image
    T=[t for t in json.load(open(MAPS+'copper-tiles.json'))['t'] if t[0]==1 and t[1]==4][0]
    print(sorted(os.listdir(MAPS+'copper-d17'))[:3])
    J=json.load(open(MAPS+'copper-d17/copper-tiles.json')) if os.path.exists(MAPS+'copper-d17/copper-tiles.json') else None
    q=[t for t in (J or {'t':[T]})['t'] if t[0]==1 and t[1]==4][0]
    p=np.array(Image.open(MAPS+'copper-d17/copper-t1_4-h.png').convert('RGB')).astype('f4');h=q[4]+(p[...,0]*256+p[...,1])*.02;print('thin snow m',h[int((by-3072)/2),int((bx-768)/2)]-z0)
# whole box
print('returns',len(A),'first',(A[:,4]==1).sum(),'ground',(A[:,3]==2).sum(),'other',(A[:,3]==1).sum(),'only one return',(A[:,5]==1).mean(),'max returns',A[:,5].max())
print('angles',A[:,9].min(),A[:,9].max(),'z',A[:,2].min(),A[:,2].max())
T=trees('copper');o=(T[:,0]>=1120)&(T[:,0]<1760)&(T[:,1]>=3320)&(T[:,1]<3960);print('trees',o.sum(),np.percentile(T[o,2]*3.281,[0,10,50,90,100]))
# rate of the laser and the ground speed
for l in(904,905):
    k=A[A[:,8]==l];t=k[:,7];print(l,'pulses a second in the box',((k[:,4]==1).sum()/(t.max()-t.min())).round())
    m=np.abs(k[:,9])<2 if (np.abs(k[:,9])<2).sum()>1000 else np.abs(k[:,9]-np.median(k[:,9]))<2;q=k[m];p=np.polyfit(q[:,7]-q[0,7],q[:,0],1)[0],np.polyfit(q[:,7]-q[0,7],q[:,1],1)[0];print('   moves m/s',np.hypot(*p).round(1),'heading',np.degrees(np.arctan2(p[0],-p[1])).round())
