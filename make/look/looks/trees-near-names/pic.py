# pic.py pts.npz key x0 x1 y0 y1 k out.png: bare hillshade, canopy over it, cables, and our map's trees (circles)
import sys,numpy as np,scipy.ndimage as nd
from scipy.interpolate import griddata
from PIL import Image,ImageDraw
P=np.load(sys.argv[1])[sys.argv[2]];x0,x1,y0,y1=map(float,sys.argv[3:7]);k=float(sys.argv[7]);r=.25
P=P[(P[:,0]>=x0)&(P[:,0]<x1)&(P[:,1]>=y0)&(P[:,1]<y1)];W,H=int((x1-x0)/r),int((y1-y0)/r)
def grid(Q,f):
    A=np.full((H,W),np.nan);i=((Q[:,0]-x0)/r).astype(int);j=((Q[:,1]-y0)/r).astype(int);o=np.argsort(Q[:,2]*(1 if f=='max' else -1));A[j[o],i[o]]=Q[o,2];return A
G=P[np.isin(P[:,3],[2,8,20,21])];g=grid(G,'min');jj,ii=np.nonzero(~np.isnan(g));yy,xx=np.mgrid[:H,:W];z=griddata((jj,ii),g[jj,ii],(yy,xx),'linear');z[np.isnan(z)]=np.nanmean(z);z=nd.gaussian_filter(z,.7)
c=grid(P[~np.isin(P[:,3],[7,18])],'max');h=c-z
gy,gx=np.gradient(z,r);n=np.stack([-gx,-gy,np.ones_like(z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([-.5,-.6,.62]);s=np.clip(n@(L/np.linalg.norm(L)),0,1)
im=np.stack([s*255]*3,-1);sl=np.degrees(np.arctan(np.hypot(gx,gy)));m=np.clip((sl-50)/15,0,1)[...,None];im=im*(1-.5*m)+np.array([255,110,0])*.5*m
t=np.nan_to_num(np.clip(h/12,0,1));q=(np.nan_to_num(h)>1)[...,None];im=np.where(q,np.stack([30+0*t,90+165*t,40+0*t],-1),im)
I=Image.fromarray(im.astype('u1')).resize((int((x1-x0)*k),int((y1-y0)*k)),0);d=ImageDraw.Draw(I);Q=lambda a,b:((a-x0)*k,(b-y0)*k)
T=np.fromfile('/root/w/site8/altabird-trees.bin','<u2').reshape(-1,3)/10
for a,b,e in T[(T[:,0]>x0)&(T[:,0]<x1)&(T[:,1]>y0)&(T[:,1]<y1)]:u,v=Q(a,b);R=max(1.1,e*.17)*k;d.ellipse([u-R,v-R,u+R,v+R],outline=(255,0,255));d.text((u-6,v-5),'%.0f'%e,fill=(255,0,255))
st=10
for v in range(int(x0),int(x1)+1,st):d.line([Q(v,y0),Q(v,y1)],fill=(150,150,220));d.text((Q(v,y0)[0]+2,1),str(v),fill=(255,0,0))
for v in range(int(y0),int(y1)+1,st):d.line([Q(x0,v),Q(x1,v)],fill=(150,150,220));d.text((1,Q(x0,v)[1]+1),str(v),fill=(255,0,0))
I.save(sys.argv[8]);np.savez('/tmp/'+sys.argv[8].replace('.png','.npz'),z=z,h=h)
