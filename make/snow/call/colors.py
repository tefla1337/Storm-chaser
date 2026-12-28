# the forecast snow view's bands: where each one starts (inches) and its color. The only place either is set; patchlive.py puts them in the page
# Aybars, Dec 28 2026: wider bands than the first inch by inch scale, and this set ("Radar") over "Cool to hot"
import numpy as np
EDGE=[0,3,6,10,14,18,24]
COLS=['#86b4d2','#2464dc','#17a06c','#f2cb24','#ef6b1f','#b01530','#641a8c']
h=lambda c:np.array([int(c[i:i+2],16) for i in (1,3,5)],float)
def lab(c):
    c=c/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); q=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])@c/np.array([.9505,1,1.089]); f=np.where(q>.008856,np.cbrt(q),7.787*q+16/116); return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
if __name__=='__main__':      # how far apart neighbors look (CIE Lab; above about 25 is easy to tell apart)
    L=[lab(h(c)) for c in COLS]; print([round(float(np.linalg.norm(b-a))) for a,b in zip(L,L[1:])])
