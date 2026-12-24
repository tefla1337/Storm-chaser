# choose tiles: newest survey first; an older tile is used only where newer ground is missing
import json,re,os,math,numpy as np,rasterio,concurrent.futures as cf
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt')
P=dict(winterpark=['CO_ArapahoRooseveltPikeNF_D23','CO_DRCOG_2020_B20'],abasin=['CO_DRCOG_2020_B20','CO_Central_and_WesternCO_2016_A16'],steamboat=['CO_CONMGaps_D24','CO_NorthwestCO_2020_D20'],snowmass=['CO_CONMGaps_D24','CO_SanLuisJuanMiguel_2020_D20'],highlands=['CO_CONMGaps_D24','CO_SanLuisJuanMiguel_2020_D20'],altabird=['NV_USFSR4_D23','USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019'],jackson=['WY_GrandTetonNP_D22','WY_North_Converse_2020_D20'])
B=json.load(open('/root/w/sm/make/box.json'));S=json.load(open('/mnt/project-files/wind-loading/areas/s3.json'));D=json.load(open('/root/w/laslist.json'));OUT=[];k=20
def mask(n,sv):
    a,b,c,d,s=B[n];W,H=round((c-a)/k),round((d-b)/k);m=np.zeros((H,W),bool)
    for r in S[n]:
        if r[1]!=sv:continue
        with rasterio.open('/vsicurl/https://prd-tnm.s3.amazonaws.com/'+r[3]) as f:
            v=f.read(1,out_shape=(f.height//16,f.width//16)).astype('f4');v[(v<500)|(v>5000)]=np.nan;z=np.full((H,W),np.nan,'f4');reproject(v,z,src_transform=f.transform*f.transform.scale(f.width/v.shape[1],f.height/v.shape[0]),src_crs=f.crs,dst_transform=from_origin(a,d,k,k),dst_crs=s,src_nodata=np.nan,dst_nodata=np.nan,resampling=Resampling.nearest);m|=~np.isnan(z)
    return m
def one(n):
    new=mask(n,P[n][0]);np.save(f'/root/w/all/{n}-new.npy',new);a,b,c,d,s=B[n];o=[]
    for i,sv in enumerate(P[n]):
        for t in D[n]:
            if sv not in t['u']:continue
            x0,y0,x1,y1=transform_bounds(4326,s,*t['b']);X0,X1=max(0,int((x0-a)/k)),min(new.shape[1],math.ceil((x1-a)/k));Y0,Y1=max(0,int((d-y1)/k)),min(new.shape[0],math.ceil((d-y0)/k))
            if X1<=X0 or Y1<=Y0:continue
            if i and new[Y0:Y1,X0:X1].mean()>.985:continue
            o.append(dict(m=n,i=i,u=t['u'],s=t['s']))
    return o
with cf.ThreadPoolExecutor(7) as p:
    for o in p.map(one,P):OUT+=o;print(o[0]['m'],len(o),'%.1f GB'%(sum(t['s'] for t in o)/1e9))
u={}
for t in OUT:u.setdefault(t['u'],dict(u=t['u'],s=t['s'],m=[]))['m'].append([t['m'],t['i']])
json.dump(list(u.values()),open('/root/w/plan.json','w'));print(len(u),'files %.1f GB'%(sum(t['s'] for t in u.values())/1e9))
