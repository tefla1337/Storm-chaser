# pov.py: what a helmet camera would see, from the laser points alone (cables drawn on the measured ropes)
import numpy as np,sys
from PIL import Image,ImageDraw
import os
ZP,PF,X0_,Y0_=os.environ.get('BOX','/tmp/a0.npz,sup.npz,5870,1990').split(',');X0_=int(X0_);Y0_=int(Y0_);CAB='sup' in PF
z_=np.load(ZP)['z'];D=np.load(PF);A=np.concatenate([D['s0'],D['s1']]);A=A[~np.isin(A[:,3],[7,18])]
inn=(A[:,0]>X0_)&(A[:,0]<X0_+100)&(A[:,1]>Y0_)&(A[:,1]<Y0_+90);A=A[inn];g=z_[((A[:,1]-Y0_)/.25).astype(int),((A[:,0]-X0_)/.25).astype(int)];h=A[:,2]-g
# dense ground
yy,xx=np.mgrid[0:360,0:400];gy,gx=np.gradient(z_,.25);n=np.stack([-gx,-gy,np.ones_like(z_)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);sh=np.clip(n@np.array([-.3,-.3,.9]),0,1);st=np.degrees(np.arctan(np.hypot(gx,gy)))
GP=np.c_[X0_+xx.ravel()*.25,Y0_+yy.ravel()*.25,z_.ravel()];GC=np.where((st>52).ravel()[:,None],np.array([150,100,60])*(.4+.8*sh.ravel()[:,None]),np.array([235,240,250])*sh.ravel()[:,None])
def view(cx,cy,eye,hd,pitch,sn=1.2,f=.62,W=640,H=360):
    cz=z_[int((cy-Y0_)/.25),int((cx-X0_)/.25)]+sn+eye
    a=np.radians(hd);F=np.array([np.sin(a),-np.cos(a),0]);R=np.array([np.cos(a),np.sin(a),0]);p=np.radians(pitch);U=np.array([0,0,1.]);F2=F*np.cos(p)+U*np.sin(p);U2=-F*np.sin(p)+U*np.cos(p)
    def pr(P):
        d=P-np.array([cx,cy,cz]);x=d@R;y=d@U2;q=d@F2;r=np.hypot(x,y);th=np.arctan2(r,q);k=np.where(r>1e-6,2*np.tan(th/2)/np.maximum(r,1e-6),0);return W/2+x*k*f*W/1.0*.9,H/2-y*k*f*W/1.0*.9,np.linalg.norm(d,axis=1),q
    im=np.zeros((H,W,3),'f4')+np.array([190,190,195]);zb=np.full((H,W),1e9)
    vg=(h>sn+.3)&(h<(20 if CAB else 45))&(np.hypot(A[:,0]-cx,A[:,1]-cy)>1.6)
    for P,C,s in((GP+[0,0,sn],GC,.3),(A[vg,:3],np.repeat(np.array([[40,80,40]]),vg.sum(),0)+np.clip(h[vg],0,12)[:,None]*5,.22)):
        u,v,d,q=pr(P);o=(q>.3)&(u>0)&(u<W)&(v>0)&(v<H);u,v,d,C=u[o],v[o],d[o],C[o]
        for i in np.argsort(-d):
            r=max(1,min(40,int(s/d[i]*W*.45)));U0,V0=int(u[i]),int(v[i]);b=zb[max(0,V0-r):V0+r+1,max(0,U0-r):U0+r+1];m=d[i]<b+0;b[m]=d[i];im[max(0,V0-r):V0+r+1,max(0,U0-r):U0+r+1][m]=C[i]
    I=Image.fromarray(im.clip(0,255).astype('u1'));dr=ImageDraw.Draw(I)
    for y0,z0 in () if not CAB else ((2046.2,3125.5),(2051.8,3125.5)):
        X=np.arange(5840,cx-1,.5);P=np.c_[X,y0+(X-5906.8)*.446,z0+(X-5906.8)*.735];u,v,d,q=pr(P);o=q>.5;dr.line([(a,b) for a,b in zip(u[o],v[o])],fill=(200,0,0),width=2)
    dr.text((5,5),f'{cx},{cy}',fill=(255,0,0));return I
if __name__=='__main__':
    V=[(5904,2047.5),(5906,2049),(5908,2050),(5911,2051.5),(5914,2042),(5929,2043)];o=Image.new('RGB',(1920,720))
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as p:R=list(p.map(view,*zip(*[(x,y,1.7,294,-8) for x,y in V])))
    for i,r in enumerate(R):o.paste(r,(640*(i%3),360*(i//3)))
    o.save('pov.png')
