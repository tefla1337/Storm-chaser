# Fine terrain for the 3D page: 5 m height grid, 2 m baked relief, and area steepness from the 5 m grid. Run after draw3.py.
import json,re,os,sys,math,numpy as np,scipy.ndimage as nd
from PIL import Image,ImageDraw
D=json.load(open('site/data.json'));FACE=dict(copper=185,winterpark=200,abasin=180,steamboat=95,snowmass=185,highlands=180,altabird=165,jackson=285)
for n,m in D.items():
    z=np.load(n+('-z2b.npy' if os.path.exists(n+'-z2b.npy') else '-z2.npy'));H,W=z.shape;assert (W*2,H*2)==(m['w'],m['h']),(n,z.shape,m['w'],m['h'])
    s=nd.gaussian_filter(z,1.0);nx,ny=m['w']//5,m['h']//5;jj,ii=np.mgrid[0:ny,0:nx].astype('f4');h=nd.map_coordinates(s,[(jj+.5)*2.5-.5,(ii+.5)*2.5-.5],order=1,mode='nearest')
    lo=math.floor(float(h.min()));q=math.ceil((float(h.max())-lo)/65000*1000)/1000;e=np.round((h-lo)/q).astype('u4')
    Image.fromarray(np.dstack([e>>8,e&255,e*0]).astype('u1')).save(f'site/{n}-h.png')
    gy,gx=np.gradient(nd.gaussian_filter(z,.5),2,2);l=np.sqrt(gx*gx+gy*gy+1);N=(-gx/l,1/l,-gy/l);u=lambda v:np.array(v)/np.linalg.norm(v)
    a=math.radians(FACE[n]+180+58);A=u([math.sin(a)*.8,.62,-math.cos(a)*.8]);B=u([.3,.8,.5]);dt=lambda v:np.clip(N[0]*v[0]+N[1]*v[1]+N[2]*v[2],0,1)
    # softer sun plus boosted local contrast, so gullies, cliffs and rolls read on bright snow
    l=.75*dt(A)+.25*dt(B);L=np.clip(.54+.5*l+.75*(l-nd.gaussian_filter(l,12))+.25*(l-nd.gaussian_filter(l,45)),.2,1)
    Image.fromarray(np.round(L*255).astype('u1')).save(f'site/{n}-shade.jpg',quality=84)
    sy=np.zeros_like(h);sx=np.zeros_like(h);sy[1:-1]=(h[2:]-h[:-2])/10;sx[:,1:-1]=(h[:,2:]-h[:,:-2])/10;SL=np.degrees(np.arctan(np.hypot(sx,sy)));R={r[0]:r[1] for r in m['runs']}
    for t in m['areas']:
        im=Image.new('L',(nx,ny));dr=ImageDraw.Draw(im)
        for r in t['r']:
            for p in R.get(r,'').split('M')[1:]:
                P=[tuple(float(v)/5 for v in x.split(' ')) for x in p.split('L')]
                if len(P)>3 and P[0]==P[-1]:dr.polygon(P,fill=1)
                dr.line(P,fill=1,width=8)
        k=np.array(im)>0;o=t['e'];t['e']=[int(round(float(np.percentile(h[k],p))*3.281/50)*50) for p in(3,97)]+[int(np.median(SL[k])),int(np.percentile(SL[k],90))]
        if n in('jackson','copper'):print(n,t['n'],o,'->',t['e'])
    sj=json.load(open(n+'-sun.json'))
    for t in m['areas']:t['t']=sj[t['n']]
    m.update(nx=nx,ny=ny,cs=5,lo=lo,q=q);print(n,nx,ny,'step %.3f m'%q,[round(os.path.getsize(f'site/{n}-{x}')/1e6,1) for x in('h.png','shade.jpg')],flush=True)
json.dump(D,open('site/data.json','w'),separators=(',',':'))
