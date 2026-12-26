# keep bare ground: whole centimetres above the square's lowest point, one small GeoTIFF a square. Names of maps on the command line are written again
import sys,glob,os,json,numpy as np,rasterio
from rasterio.transform import from_origin
B=json.load(open('/root/w/sm/make/box.json'));O='/mnt/project-files/sharper-terrain/bare-ground/'
for f in sorted(glob.glob('/root/w/gd/*.json')):
    n=os.path.basename(f)[:-5]
    if os.path.exists(O+n+'.tif') and n.split('-')[0] not in sys.argv[1:]:continue
    m,ij=n.split('-');i,j=map(int,ij.split('_'));z=np.load(f'/root/w/gd/{n}.npy')[120:-120,120:-120];lo=float(np.floor(z.min()));q=np.round((z-lo)*100);q=q.astype('u2' if q.max()<65536 else 'u4');b=B[m]
    with rasterio.open('/tmp/k.tif','w',driver='GTiff',width=q.shape[1],height=q.shape[0],count=1,dtype=q.dtype.name,crs=b[4],transform=from_origin(b[0]+i*768,b[3]-j*768,.5,.5),compress='deflate',predictor=2,zlevel=6) as r:r.write(q,1);r.scales=(.01,);r.offsets=(lo,)
    open(O+n+'.tif','wb').write(open('/tmp/k.tif','rb').read())
print(len(glob.glob(O+'*.tif')),sum(os.path.getsize(q) for q in glob.glob(O+'*.tif'))//1000000,'MB')
