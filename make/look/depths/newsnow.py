# snow on bare ground at any depth. fitted on the March 18 2021 scan of Snowbird (snow-depths/RULE.md)
import numpy as np,scipy.ndimage as nd
SG=(0,1,2,4,7,10,15,20);WD=(.25,.75,1.5,2.75,4.25,6.25,8.75)
G=lambda a,s:a if s==0 else nd.gaussian_filter(a,s,truncate=3.)
def sl(v):return np.degrees(np.arctan(np.hypot(*np.gradient(v,.5))))
def bands(g):
    P=[G(g,s) for s in SG];return [P[i]-P[i+1] for i in range(7)],sl(G(g,1.4)),sl(P[5])
def fill(B,D,c):return -sum((1-np.exp(-D/(c*w)))*b for w,b in zip(WD,B))
FE=np.array([0,25,35,40,44,48,52,56,60,65,70,80.]);WE=np.array([0,20,30,37,42,47,52,58,70.])
def table(T,f,w):
    a=np.interp(f,FE,np.arange(len(FE)));b=np.interp(w,WE,np.arange(len(WE)));return nd.map_coordinates(T,[a,b],order=1,mode='nearest',prefilter=False).astype('f4')
CH,AH,CU,AU=1.0,1.57,1.3,1.07   # hollows and humps, fitted on Snowbird (fit2.py)
def shares(D):
    # how much of each band is evened out, hollows then humps; shapes under about 2 m wide are never filled past level, nothing past 1.2
    o=[]
    for w in WD:
        a=np.interp(w,(1.5,4.25),(1,AH));o.append((np.minimum(a*(1-np.exp(-D/(CH*w))),1.2),AU*(1-np.exp(-D/(CU*w)))))
    return o
def fill2(g,B,D):
    h=np.clip(nd.uniform_filter(G(g,10)-g,6)/.1+.5,0,1);return -sum((u*h+v*(1-h))*b for (u,v),b in zip(shares(D),B))
WHOLE=None   # middle depth of the whole map, so every square is smoothed alike
def snow2(g,D,T):
    B,f,w=bands(g);s=np.maximum(table(T,f,w)*(D+fill2(g,B,D)),0).astype('f4')
    # deeper than any scan of ours (2.3 m): the steepness table then swings by a meter over a few feet, which left cracks. The snow surface is smoothed over 0.5 m per extra meter of depth, 2 m at most. By eye
    q=float(np.clip(((WHOLE or np.median(D))-2.3)*.5,0,2))
    if q>0:h=G(g+s,q*2);s=np.maximum(h-g,np.minimum(s,.15)).astype('f4')
    return s
