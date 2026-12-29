# sheet.py out map [cols]: every lift's chosen cable over its hits
import sys,pickle,glob,json;from rope import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
out,m=sys.argv[1:3];J=json.load(open(MAPS+'data.json'))[m]['lifts'];J=[l for l in J if len(l)>3];B=Base(m);n=len(J);f,ax=plt.subplots((n+1)//2,2,figsize=(34,3.2*((n+1)//2)));rows={(r[0],r[1]):r for r in pickle.load(open('rows.pkl','rb'))}
for a,l in zip(ax.flat,J):
    P=np.array(l[3]);q=P[:,[0,2]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];g=np.linspace(0,s[-1],500);gg=B(np.interp(g,s,q[:,0]),np.interp(g,s,q[:,1]));zz=np.interp(g,s,P[:,1]);c=np.clip(np.searchsorted(s,g,'right')-1,0,len(s)-2);L=np.diff(s)[c];v=(g-s[c])/L;zz-=L*L/2/P[c+1,3]*v*(1-v)
    for k,fn in enumerate(sorted(glob.glob(f'one/{m}-*@{l[0]}.npy'))[::-1]):
        A=np.load(fn).astype(float);t,w=along(A[:,:2],q);h=A[:,2]-np.interp(t,g,gg);w=(np.abs(w)<4)&(h>2)&(A[:,3]!=2);a.scatter(t[w],h[w],s=1.2,label=fn.split('@')[0][-18:])
    a.plot(g,zz-gg,'r',lw=1);a.plot(s,P[:,1]-np.interp(s,g,gg),'k^',ms=4);a.set_ylim(0,40 if 'tram' not in l[2] else 130);a.set_title(f'{l[0]} ({rows[m,l[0]][2]})',fontsize=9);a.grid(alpha=.3);a.margins(x=.01);a.legend(fontsize=7)
plt.tight_layout();plt.savefig(out,dpi=48)
