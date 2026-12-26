"""3 of 3. The straight lines in research/our_start.py (RATIO, CREST), from fit.npy: by place, and fitted on one half of the fields and read on the other."""
import numpy as np
r=np.load('fit.npy'); alta,pp,R,t4,t24,w4,w24,e,tg,u5,v5,u8,v8,ug,vg,u1,v1=r.T
wet=pp>.1; print('fields',len(r)//2,'wet',wet.sum(),'alta',(wet&(alta==1)).sum())
def fit(n,X,y,m=wet):
    X=np.column_stack([np.ones(len(y)),*X]); sw=np.sqrt(pp[m]); b=np.linalg.lstsq((X[m].T*sw).T,y[m]*sw,rcond=None)[0]; d=X@b-y
    k=lambda s:'%.3f'%((pp*(X@b))[s].sum()/(pp*y)[s].sum())
    print(f'{n:26}',b.round(4),'w.rmse %.2f'%np.sqrt((pp*d**2)[m].sum()/pp[m].sum()),'water-weighted level: Alta',k(m&(alta==1)),'Jackson',k(m&(alta==0)),'warm',k(m&(t4>266)),'cold',k(m&(t4<258)),'windy',k(m&(w4>15)))
    return b
s5=np.hypot(ug,vg); mx=lambda a:np.hypot(a*u8+(1-a)*u5,a*v8+(1-a)*v5)
fit('R~E,vg500',[e,s5],R); [fit(f'R~E,mix{a}',[e,mx(a)],R) for a in (.25,.35,.5)]
fit('R~G,vg500',[tg,s5],R); [fit(f'R~G,mix100m {a}',[tg,np.hypot(a*u1+(1-a)*ug,a*v1+(1-a)*vg)],R) for a in (.25,.4,.5,.6)]; fit('R~G,s5,s100',[tg,s5,np.hypot(u1,v1)],R)
fit('T~E',[e],t4); fit('T~G',[tg],t4); print('spread of R, water-weighted',np.sqrt(np.cov(R[wet],aweights=pp[wet])).round(2))
print('--- by place, chosen')
for c,n in ((1,'Alta'),(0,'Jackson')):
    m=wet&(alta==c); print(n); fit('European',[e,mx(.5)],R,m); fit('American',[tg,s5,np.hypot(u1,v1)],R,m); fit('T European',[e],t4,m); fit('T American',[tg],t4,m)
    # does it hold on dates not used? fit on odd, read on even fields
    i=np.arange(len(r))//8%2==0
    for nm,X in (('European',[e,mx(.5)]),('American',[tg,s5,np.hypot(u1,v1)])):
        X=np.column_stack([np.ones(len(R)),*X]); a=m&i; sw=np.sqrt(pp[a]); b=np.linalg.lstsq((X[a].T*sw).T,R[a]*sw,rcond=None)[0]; q=m&~i
        print('   other half',nm,'level %.3f rmse %.2f'%((pp*(X@b))[q].sum()/(pp*R)[q].sum(),np.sqrt((pp*(X@b-R)**2)[q].sum()/pp[q].sum())))
