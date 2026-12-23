import urllib.request,urllib.parse,sys,os,json,time
R={'copper':(-106.21,39.435,-106.10,39.52,13),'winterpark':(-105.82,39.835,-105.73,39.905,13),'abasin':(-105.91,39.605,-105.84,39.66,13),
'steamboat':(-106.80,40.42,-106.69,40.50,13),'snowmass':(-107.00,39.135,-106.91,39.215,13),'highlands':(-106.89,39.115,-106.83,39.19,13),
'altabird':(-111.69,40.545,-111.58,40.605,12),'jackson':(-110.90,43.56,-110.81,43.625,12)}
import math
def utm(lon,lat,z):
    a=6378137;f=1/298.257223563;k=.9996;e2=f*(2-f);ep=e2/(1-e2);p=math.radians(lat);l=math.radians(lon-(z*6-183))
    n=a/math.sqrt(1-e2*math.sin(p)**2);T=math.tan(p)**2;C=ep*math.cos(p)**2;A=l*math.cos(p)
    M=a*((1-e2/4-3*e2**2/64)*p-(3*e2/8+3*e2**2/32)*math.sin(2*p)+15*e2**2/256*math.sin(4*p))
    return 500000+k*n*(A+(1-T+C)*A**3/6),k*(M+n*math.tan(p)*(A*A/2+(5-T+9*C)*A**4/24))
def get(u,f):
    if os.path.exists(f):return
    for i in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'terrain-script/1.0'}),timeout=120).read()
            if len(b)<5000:raise Exception(b[:200])
            open(f,'wb').write(b);return
        except Exception as e:print(f,e);time.sleep(4)
M={}
if __name__=='__main__':
  for n,(w,s,e,nn,z) in R.items():
    P=[utm(x,y,z) for x in(w,e) for y in(s,nn)];x0=min(p[0] for p in P)//10*10-900;x1=max(p[0] for p in P)//10*10+900;y0=min(p[1] for p in P)//10*10-900;y1=max(p[1] for p in P)//10*10+900
    nx,ny=int((x1-x0)/10),int((y1-y0)/10);sr=26900+z;M[n]=(x0,y1,nx,ny,z)
    q=dict(bbox=f'{x0},{y0},{x1},{y1}',bboxSR=sr,imageSR=sr,size=f'{nx},{ny}',format='tiff',f='image')
    get('https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?'+urllib.parse.urlencode({**q,'pixelType':'F32','interpolation':'RSP_BilinearInterpolation'}),n+'-dem.tif')
    get('https://imagery.geoplatform.gov/iipp/rest/services/Vegetation/USFS_EDW_NLCD_TCC_CONUS/ImageServer/exportImage?'+urllib.parse.urlencode({**q,'interpolation':'RSP_NearestNeighbor'}),n+'-tcc.tif')
    mx,my=(w+e)/2,(s+nn)/2
    for i,b in enumerate([(w,s,mx,my),(mx,s,e,my),(w,my,mx,nn),(mx,my,e,nn)]):get('https://api.openstreetmap.org/api/0.6/map?bbox=%s,%s,%s,%s'%b,f'{n}-{i}.osm')
  json.dump(M,open('meta.json','w'))
