import sys,datetime,time,re,urllib.request,urllib.parse
B='https://noaa-nbm-grib2-pds.s3.amazonaws.com'
y=int(sys.argv[1]); d=datetime.date(y,11,1); end=datetime.date(y+1,4,30)
while d<=end:
    s=d.strftime('%Y%m%d')
    q=urllib.parse.urlencode({'list-type':'2','prefix':f'blend.{s}/00/core/blend.t00z.core.f2'})
    try:
        t=urllib.request.urlopen(f'{B}/?{q}',timeout=60).read().decode()
        fh=sorted(int(x) for x in re.findall(r'core\.f(\d{3})\.co\.grib2<',t))
        print(s,len(fh),max(fh) if fh else 0,flush=True)
    except Exception as e: print(s,'ERR',e,flush=True)
    time.sleep(0.2); d+=datetime.timedelta(1)
