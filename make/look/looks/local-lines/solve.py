import numpy as np,glob,json
from PIL import Image
from scipy.ndimage import map_coordinates as mc
from scipy.optimize import least_squares
D=np.load('dem.npy',mmap_mode='r');X0=Y0=768
def H(x,y): return mc(D,[(np.atleast_1d(y)-Y0)*2,(np.atleast_1d(x)-X0)*2],order=1,mode='nearest')
F=1115.
def img(k): return np.array(Image.open(glob.glob(f'/tmp/claude-tool-results/*/*{k}*.jpg')[0]).convert('RGB')).astype(int)
def cam(t): # tram, from the two frames solved with tie points
    y=2760.8+2.61*(t-54.5);z=3072.4+1.6*(t-54.5);return np.array([2191+(y-2560)*.4145,y,z])
def basis(yaw,pit,rol):
    f=np.array([np.cos(pit)*np.sin(yaw),-np.cos(pit)*np.cos(yaw),np.sin(pit)]);r=np.array([np.cos(yaw),np.sin(yaw),0]);u=np.array([-np.sin(pit)*np.sin(yaw),np.sin(pit)*np.cos(yaw),np.cos(pit)])
    return f,r*np.cos(rol)+u*np.sin(rol),-r*np.sin(rol)+u*np.cos(rol)
def horizon(c,az,far=1500):
    t=np.arange(40,far,1.);x=c[0]+np.outer(np.sin(az),t);y=c[1]-np.outer(np.cos(az),t);e=(H(x.ravel(),y.ravel()).reshape(x.shape)-c[2])/t
    e[(x<X0)|(x>X0+3070)|(y<Y0)|(y>Y0+3070)]=-9;k=e.argmax(1);return e.max(1),t[k]
def sky(im,x0,y0,w,h):  # first row from the top that is not blue sky
    a=im[y0:y0+h,x0:x0+w];r,g,b=a[...,0],a[...,1],a[...,2];blue=(b-r>38)&(b>120)
    out=np.full(w,np.nan)
    for i in range(w):
        q=np.where(~blue[:,i])[0];q=q[q>16]
        if len(q) and q[0]>18: out[i]=q[0]
    return out
def solve(im,x0,y0,w,h,cx0,cx1,cy0,cy1,t,yaw0=-2.26,pit0=.03,c=None):
    s=sky(im,x0,y0,w,h);i=np.arange(4,w-4,6);v=s[i];ok=np.isfinite(v);i=i[ok];v=v[ok]
    px=(cx0+(i+.5)/w*(cx1-cx0))*1280;py=(cy0+(v+.5)/h*(cy1-cy0))*720;c=cam(t) if c is None else c
    azg=np.arange(-3.9,-.3,.0025);el,ds=horizon(c,azg)
    def res(p):
        f,r,u=basis(*p);d=f+np.outer((px-640)/F,r)+np.outer((360-py)/F,u);az=np.arctan2(d[:,0],-d[:,1]);e=d[:,2]/np.hypot(d[:,0],d[:,1])
        az=np.where(az>0,az-2*np.pi,az);g=np.interp(az,azg,el);q=(e-g)*F  # trees stand above the ground line: one-sided
        return np.r_[np.where(q>0,.4*np.minimum(q,30),q)/4,p[2]/.02,(p[1]-pit0)/.3]
    best=None
    for yy in np.arange(yaw0-.35,yaw0+.36,.05):
        q=least_squares(res,[yy,pit0,0],loss='soft_l1',bounds=([yaw0-.6,-.25,-.06],[yaw0+.6,.4,.06]),x_scale=[.05,.05,.02])
        if best is None or q.cost<best.cost:best=q
    return best.x,best.cost/len(px),c
def toworld(p,c,px,py):
    f,r,u=basis(*p);d=f+(px-640)/F*r+(360-py)/F*u;d/=np.linalg.norm(d);t=np.arange(40,1200,.5);P=c+np.outer(t,d);b=np.where(P[:,2]<=H(P[:,0],P[:,1]))[0];return P[b[0]] if len(b) else np.full(3,np.nan)
M=[] # name,t,screenshot,cell x0,y0,w,h,crop,dot x,y in the cell
A='341872';B='328099';C='344290';E='347038';G='358130';K='360410';L='363208'
cr=(0,.72,.12,.5);ce=(0,.72,.1,.48);cg=(.1,.82,.05,.45);ck=(0,.72,.05,.45);cl=(0,1,.02,.55)
def add(n,t,k,col,row,cw,ch,crop,x,y): M.append((n,t,k,col*cw,row*ch,cw,ch,crop,x,y))
for t,c_,r_,x,y,n in((44.4,0,0,334,51,'FZ Shoulder'),(44.8,1,0,343,66,'FZ Shoulder'),(45.2,0,1,349,82,'FZ Shoulder'),(46.8,0,3,353,55,'FZ Baby Triple'),(47.2,1,3,357,69,'FZ Baby Triple'),(47.6,0,4,363,83,'FZ Baby Triple')): add(n,t,A,c_,r_,597,177.4,cr,x,y)
for t,c_,r_,x,y,n in((48.8,0,1,348,58,'FZ Girlfriend'),(49.1,1,1,356,73,'FZ Girlfriend'),(49.6,0,2,366,100,'FZ Girlfriend'),(51.2,0,3,350,78,'FZ cliff 12'),(53.3,1,3,342,68,'FZ Center')): add(n,t,B,c_,r_,600.5,178.4,cr,x,y)
for t,c_,r_,x,y,n in((53,0,0,333,61,'FZ Center'),(53.6,1,0,345,76,'FZ Center'),(54.2,0,1,357,91,'FZ Center'),(55.4,1,1,328,77,'Reef Cliff'),(58.6,0,2,322,72,'Reef Chute'),(59.4,1,2,343,86,'Reef Chute'),(60.2,0,3,361,102,'Reef Chute')): add(n,t,C,c_,r_,597,177.4,cr,x,y)
for t,c_,r_,x,y,n in((66.4,1,0,247,51,'Ivory Tower'),(67.2,0,1,260,75,'Ivory Tower'),(68,1,1,274,97,'Ivory Tower'),(69,0,2,339,74,'Elevator'),(70,1,2,356,100,'Elevator'),(71,0,3,375,127,'Elevator'),(72,1,3,275,79,'Death Chute'),(73,0,4,288,106,'Death Chute'),(74,1,4,307,131,'Death Chute')): add(n,t,E,c_,r_,597,177.4,ce,x,y)
for t,c_,r_,x,y,n in((79,0,0,230,182,'Grey cliff'),(79.6,1,0,226,107,'Squirrel Chute'),(80.4,0,1,232,132,'Squirrel Chute'),(81.2,1,1,238,158,'Squirrel Chute'),(82,0,2,244,182,'Squirrel Chute'),(83.6,1,2,204,128,'Diagonal'),(84.4,0,3,240,163,'Diagonal')): add(n,t,G,c_,r_,597,186.8,cg,x,y)
for t,c_,r_,x,y,n in((93.4,0,1,106,112,'Scythe'),(94.4,1,1,221,154,'Scythe'),(95.6,0,2,251,69,'Jaws straight'),(96.6,1,2,352,121,'Jaws straight'),(98.6,1,3,393,151,'Jaws Cliff')): add(n,t,K,c_,r_,597,186.8,ck,x,y)
for t,c_,r_,x,y,n in((100,1,0,254,79,'Jaws'),(100.8,0,1,263,81,'Jaws'),(101.6,1,1,206,63,'Flux Capacitor'),(102.4,0,2,223,89,'Flux Capacitor'),(103.2,1,2,242,116,'Flux Capacitor'),(105,0,3,148,86,'Great Scott'),(107,1,3,271,171,'Hanging Bowl'),(110,1,4,55,166,'Hanging Bowl')): add(n,t,L,c_,r_,597,178.6,cl,x,y)
if __name__=='__main__':
    from PIL import ImageDraw
    DR={}
    im={};R=[];yaw=-2.26
    for n,t,k,x0,y0,w,h,q,x,y in M:
        if k not in im:im[k]=img(k)
        p,cost,c=solve(im[k],int(round(x0)),int(round(y0)),int(w),int(h),*q,t,yaw0=-2.26+(max(t-75,0)*.008),pit0=.02+max(t-75,0)*.004)
        px=(q[0]+x/w*(q[1]-q[0]))*1280;py=(q[2]+y/h*(q[3]-q[2]))*720;W=toworld(p,c,px,py)
        if k not in DR:DR[k]=Image.fromarray(im[k].astype(np.uint8))
        g=ImageDraw.Draw(DR[k]);az=np.arange(-3.9,-.3,.0025);el,_=horizon(c,az);f,r,u=basis(*p);d=np.stack([np.sin(az),-np.cos(az),el],1);zz=d@f;pp=np.stack([640+F*(d@r)/zz,360-F*(d@u)/zz],1)[zz>.2]
        X=x0+(pp[:,0]/1280-q[0])/(q[1]-q[0])*w;Y=y0+(pp[:,1]/720-q[2])/(q[3]-q[2])*h
        for a,b in zip(X,Y):
            if x0<=a<x0+w and y0<=b<y0+h:g.point((a,b),fill=(255,0,0));g.point((a,b+1),fill=(255,0,0))
        R.append((n,t,*W));print(f'{n:16}{t:6} yaw {p[0]:.3f} pit {p[1]:.3f} rol {p[2]:.3f} fit {cost:.2f}  ->',np.round(W,1))
    json.dump(R,open('marks.json','w'))
    for k in DR:DR[k].save(f'chk-{k}.png')
