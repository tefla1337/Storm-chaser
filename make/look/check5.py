# numbers to look at before a mountain goes live. check5.py <map> <new maps folder> <old maps folder>
import json,sys,os,numpy as np
from PIL import Image
m,A,B=sys.argv[1:];J=json.load(open(f'{A}/{m}-tiles.json'))['t'];im=lambda n:np.asarray(Image.open(f'{A}/{m}-t{n}'));H={};L={h:{} for h in(8,12,15)};bad=[]
for i,j,w,h,lo,r in J:
    n=f'{i}_{j}-'
    for e in['photo']+['rock']*r+['lit-cloud']+[f'lit-{q}' for q in range(8,16)]:
        try:
            q=im(n+e+'.webp');k=q.shape[:2]
            if k!=(h*2,w*2):bad.append((n+e,k,(h*2,w*2)))
            if e[4:] in('8','12','15') and e[:3]=='lit':L[int(e[4:])][i,j]=(q[0].mean(1),q[-1].mean(1),q[:,0].mean(1),q[:,-1].mean(1))
        except Exception as x:bad.append((n+e,repr(x)[:60]))
    q=im(n+'h.png').astype('f4');H[i,j]=(q[...,0]*256+q[...,1])*.02+lo
    if q.shape[:2]!=(h//2+1,w//2+1):bad.append((n+'h',q.shape))
print(m,len(J),'squares; files wrong:',bad[:6] or 'none')
S=[];br={h:[] for h in L}
for(i,j),a in H.items():
    for b,x,y,p,q in((H.get((i+1,j)),a[:,-1],0,3,2),(H.get((i,j+1)),a[-1],1,1,0)):
        if b is None:continue
        v=b[:,0] if y==0 else b[0];k=min(len(x),len(v));d=v[:k]-x[:k];S.append((abs(np.median(d)),abs(d).max(),(i,j),'right' if y==0 else 'below'));o=(i+1,j) if y==0 else (i,j+1)
        for h in L:u,z=L[h][i,j][p],L[h][o][q];k=min(len(u),len(z));br[h].append((abs(u[:k]-z[:k])>12).mean())
S.sort(reverse=True);print('height steps at shared edges, worst middle',[(round(float(s[0]),2),round(float(s[1]),2),*s[2:]) for s in S[:3]],'largest',round(float(max(s[1] for s in S)),2));print('edge length with a jump in light: ',{h:'%.1f%% (worst edge %.0f%%)'%(100*np.mean(v),100*max(v)) for h,v in br.items()})
t=lambda F:np.fromfile(f'{F}/{m}-trees.bin','<u2').reshape(-1,3);a,b=t(A),t(B);print('trees',len(b),'to',len(a),'added',len(set(map(tuple,a))-set(map(tuple,b))))
