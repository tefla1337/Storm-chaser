# the shape that gives the photo's outline (5 s). mk.py uses rounded values of it
from pil import *
import multiprocessing as mp,time
G=ground(H);us=[o[0] for o in OBS];vo=np.array([o[1] for o in OBS])
q0=np.load('fit.npy')
def co(p):
    q=q0.copy();S=pillow(G,p[:9],False);c=cam(q);s=silh(c,S,us);return (np.minimum(np.abs(s-vo)/12,8)**2).sum()+((p[3]-45)/25)**2+((p[8]-.6)/.5)**2+((p[7]-2)/1.5)**2+((p[6]-1.2)/1)**2+(np.hypot(p[0]-P[0],p[1]-P[1])/1.5)**2
B=[(1324,1330),(3790,3797),(.6,3.2),(10,80),(-5,30),(45,78),(.6,3),(1,4),(.2,1.4)]
from scipy.optimize import minimize
S0=[[1326.6,3794,1.7,45,5,62,1.2,2,.6],[1326,3793,2.2,30,0,65,2,2,.5],[1327,3794.5,1.4,55,10,58,1,2.5,.6],[1326.5,3793.5,2,15,3,70,1.5,2,.4]]
def go(k):
    x0=np.array(S0[k]);sp=np.array([1,1,.5,15,6,6,.5,.5,.2]);f=lambda u:co(np.clip(x0+u*sp,[b[0] for b in B],[b[1] for b in B]))
    r=minimize(f,np.zeros(9),method='Powell',options=dict(maxfev=500,xtol=.02,ftol=.003));return r.fun,np.clip(x0+r.x*sp,[b[0] for b in B],[b[1] for b in B])
if __name__=='__main__':
    t=time.time();co([P[0],P[1],1.7,45,5,62,1.2,2,.6]);print('one',time.time()-t)
    print('no pillow',silh(cam(q0),G,us))
    with mp.get_context('fork').Pool(4) as p:R=sorted(p.map(go,range(4)),key=lambda r:r[0])
    for f,x in R:print(round(f,1),np.round(x,2).tolist())
    np.save('pfit.npy',R[0][1]);print(silh(cam(q0),pillow(G,R[0][1],False),us));print(vo)
