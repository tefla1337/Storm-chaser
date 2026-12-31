# common.py: what every script here shares. MAPS = a folder with the live maps/ files (fetch.sh makes one), WORK = where results go
import os,json,io,re,time,urllib.request,concurrent.futures as cf,numpy as np
from PIL import Image
MAPS=os.environ.get('MAPS','maps/');WORK=os.environ.get('WORK','work/');os.makedirs(WORK,exist_ok=True)
# west, south, east, north edge and UTM zone (EPSG) of each map; map metres run x east, y south from the north west corner
BOX=dict(copper=(397910,4367680,402570,4373530,26913),winterpark=(431180,4410030,435730,4416030,26913),abasin=(423320,4385040,426670,4388850,26913),steamboat=(346390,4477080,352960,4482400,26913),highlands=(337460,4332380,340250,4338860,26913),altabird=(442800,4488660,449460,4493730,26912),jackson=(509830,4824880,514640,4828810,26912))
# laser surveys on the open AWS copy, best first. Highlands' good one (CO_CONMGaps_2_D24, 2024) is only on USGS's own server: make/look/getlaz.py and split.py on storm-maps
C16='USGS_LPC_CO_Central_Western_2016_LAS_2018'
SCAN=dict(copper=[C16],abasin=[C16],winterpark=['CO_DRCOG_3_2020'],steamboat=['CO_NWCO_2_2020'],altabird=['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'],jackson=['WY_NConverse_5_2020','WY_NConverse_3_2020'],highlands=[])
def data(m):return json.load(open(MAPS+'data.json'))[m]
def lines(m,kind):   # [(name, [array of points, ...])]
    return [(r[0],[np.array([(float(a),float(b)) for a,b in re.findall(r'(-?[\d.]+) (-?[\d.]+)',s)]) for s in r[1].split('M') if s.strip()]) for r in data(m)[kind]]
def heights(m):      # the map's winter snow surface at half a metre, one array, row = y*2, column = x*2
    f=f'{WORK}{m}-snow05.npy'
    if os.path.exists(f):return np.load(f,mmap_mode='r')
    from scipy.ndimage import map_coordinates as mc
    T=json.load(open(f'{MAPS}{m}-tiles.json'))['t'];S=1536;Z=np.full(((max(t[1] for t in T)+1)*S,(max(t[0] for t in T)+1)*S),np.nan,'f4')
    for q in T:
        i,j=q[:2];p=np.array(Image.open(f'{MAPS}{m}-t{i}_{j}-h.png').convert('RGB')).astype('f4');h=q[4]+(p[...,0]*256+p[...,1])*.02;n=(h.shape[1]-1)*4+1;k=(h.shape[0]-1)*4+1
        g=mc(h,np.meshgrid(np.arange(k)/4,np.arange(n)/4,indexing='ij'),order=1).astype('f4');fp=f'{MAPS}{m}-t{i}_{j}-fine.webp'
        if os.path.exists(fp):
            a=np.array(Image.open(fp).convert('RGB')).astype('f4')[...,0]
            if a.shape==g.shape:g+=(a-128)*.05
        g=g[:S,:S];Z[j*S:j*S+g.shape[0],i*S:i*S+g.shape[1]]=g
    np.save(f,Z);return np.load(f,mmap_mode='r')
def trees(m):        # x, y, height in metres
    return np.fromfile(f'{MAPS}{m}-trees.bin','<u2').reshape(-1,3)/10.
def get(u):
    for k in range(6):
        try:return urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
