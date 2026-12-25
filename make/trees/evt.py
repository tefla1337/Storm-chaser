import json,subprocess,sys,numpy as np,io
from PIL import Image
B=json.load(open('/home/user/tefla1337/storm-chaser/make/box.json'));D=json.load(open('/home/user/mock/site/data.json'))
import csv,os
from concurrent.futures import ThreadPoolExecutor
def get(m):
    a,b,c,d,e=B[m];w,h=round((c-a)/30),round((d-b)/30);p=f'/home/user/w/evt-{m}.tif'
    u=f'https://lfps.usgs.gov/arcgis/rest/services/Landfire_LF2024/LF2024_EVT_CONUS/ImageServer/exportImage?bbox={a},{b},{c},{d}&bboxSR={e}&imageSR={e}&size={w},{h}&format=tiff&pixelType=S16&interpolation=RSP_NearestNeighbor&f=image'
    subprocess.run(['curl','-s','-m','90','-o',p,u]);return m
list(ThreadPoolExecutor(4).map(get,B))
subprocess.run(['curl','-s','-m','60','-o','/home/user/w/evt.json','https://lfps.usgs.gov/arcgis/rest/services/Landfire_LF2024/LF2024_EVT_CONUS/ImageServer/rasterAttributeTable?f=json'])
N={}
try:
    for f in json.load(open('/home/user/w/evt.json'))['features']:
        q=f['attributes'];N[q.get('Value',q.get('VALUE'))]=q.get('EVT_NAME') or str(q)
except Exception as x:print('rat',x,open('/home/user/w/evt.json').read()[:300])
for m in B:
    A=np.asarray(Image.open(f'/home/user/w/evt-{m}.tif')).astype(int);R=D[m];T=np.fromfile(f'/home/user/mock/site/{m}-trees.bin','<u2').reshape(-1,3)/10
    H=np.asarray(Image.open(f'/home/user/mock/site/{m}-h.png').convert('RGB')).astype(float);z=R['lo']+(H[...,0]*256+H[...,1])*R['q']
    j=np.clip((T[:,1]/30).astype(int),0,A.shape[0]-1);i=np.clip((T[:,0]/30).astype(int),0,A.shape[1]-1);k=A[j,i];e=z[np.clip((T[:,1]/R['cs']).astype(int),0,z.shape[0]-1),np.clip((T[:,0]/R['cs']).astype(int),0,z.shape[1]-1)]*3.28084
    print('\n',m,len(T),'elev ft',int(z.min()*3.28),int(z.max()*3.28))
    for v,n in sorted(zip(*np.unique(k,return_counts=True)),key=lambda q:-q[1])[:9]:print('  %5.1f%% %s  ft %s  h_m %s'%(100*n/len(T),N.get(int(v),v),np.percentile(e[k==v],[10,50,90]).astype(int),np.percentile(T[k==v,2],[50,90]).round()))
