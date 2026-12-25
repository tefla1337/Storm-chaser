# Which trees stand where, on a 10 m grid: woods.py <map> ... writes <map>-woods.png (R kind, G rime 0-255, B the evergreen kind in a mixed cell)
# kinds: 0 spruce and fir, 1 lodgepole, 2 leafless (aspen), 3 conifers and aspen mixed, 4 Douglas-fir, 5 limber or whitebark pine, 6 oak and tall shrubs
# from LANDFIRE 2024 vegetation types (30 m) and the middle of 9 clear Sentinel-2 scenes from late October, 2022 to 2025: leaves are off and snow isn't down yet, so greenness splits cleanly in two, near .45 for aspens and .75 for conifers
import sys,json,numpy as np,scipy.ndimage as nd
from PIL import Image
W='/home/user/w/';S='/home/user/mock/site/';D=json.load(open(S+'data.json'))
# rime, feet where it starts and where it is full, and how much. Set from how white dense conifers stay on clear winter days, and Steamboat Magazine's "ghost trees" near the summit. A drawing rule
RIME=dict(steamboat=(9000,10000,1.),jackson=(9000,10200,.45))
for m in sys.argv[1:]:
    G=D[m];w,h=G['w']//10,G['h']//10;q=np.load(W+f'fall-{m}.npz');A=q['a'].astype('f4');R=np.clip((A[:,0]-1000)/1e4,.001,1.5);N=np.clip((A[:,1]-1000)/1e4,.001,1.5)
    ok=np.isin(A[:,2],[4,5]);nv=np.nanmedian(np.where(ok,(N-R)/(N+R),np.nan),0)[:h,:w];gap=np.isnan(nv);nv=np.where(gap,.7,nv);c=np.load(f'/mnt/project-files/sharper-terrain/{m}-trees-for-wind.npz')['cover'][:h,:w]
    H=np.asarray(Image.open(S+f'{m}-h.png').convert('RGB')).astype(float);z=(G['lo']+(H[...,0]*256+H[...,1])*G['q'])*3.28084;z=np.asarray(Image.fromarray(z.astype('f4')).resize((w,h),1))
    E=np.asarray(Image.open(W+f'evt-{m}.tif')).astype(int);E=np.asarray(Image.fromarray(E.astype('i4')).resize((w,h),0))
    K=np.full(E.shape,255);
    for k,v in{0:[7055,7056],1:[7050],2:[7011],3:[7061],4:[7051,7052,7166],5:[7057,7020,7046],6:[7107,7106]}.items():K[np.isin(E,v)]=k
    # cells the map calls something else (roads, meadow, rock, town) take the nearest forest type
    i=nd.distance_transform_edt(K==255,return_distances=False,return_indices=True);K=K[tuple(i)]
    r=np.zeros_like(z)
    if m in RIME:a,b,s=RIME[m];r=np.clip((z-a)/(b-a),0,1)*s
    # dense cells: the satellite decides between bare, mixed and evergreen. Aspens stop near 10,800 ft in central Colorado, lower farther north
    TOP=dict(steamboat=10000,jackson=9000,altabird=9800).get(m,10800)
    d=(c>.55)&~gap;bare=d&(nv<.5)&(z<TOP);mix=d&(nv>=.5)&(nv<.6)&(z<TOP);green=d&(nv>=.6)
    con=np.where(np.isin(K,[2,3,6]),255,K);j=nd.distance_transform_edt(con==255,return_distances=False,return_indices=True);con=con[tuple(j)]
    was=K.copy();near=nd.distance_transform_edt(~np.isin(E,[7011,7061]))<=10;mix|=bare&~near&(con==K);bare=bare&(near|(con!=K))  # far from any mapped aspen a grey stand may be dead pine, so it is drawn half and half
    K=np.where(bare&~np.isin(K,[2,6]),2,K);K=np.where(mix&(K!=6),3,K);K=np.where(green&np.isin(K,[2,3,6]),con,K);K=np.where((K==5)&(z<8000),4,K);K=np.where((z>=TOP)&np.isin(K,[2,3,6]),con,K)
    Image.fromarray(np.dstack([K,r*255,con]).astype('u1')).save(S+f'{m}-woods.png',optimize=True)
    T=np.fromfile(S+f'{m}-trees.bin','<u2').reshape(-1,3);k=K[np.clip(T[:,1]//100,0,h-1),np.clip(T[:,0]//100,0,w-1)];import os
    print('%-10s'%m,'trees by kind %',(100*np.bincount(k,minlength=7)/len(k)).round(1),'changed by satellite %.0f%%'%(100*np.mean((was!=K)[c>.55])),'kB',os.path.getsize(S+f'{m}-woods.png')//1000)
