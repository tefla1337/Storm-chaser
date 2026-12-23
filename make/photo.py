import json,urllib.request,urllib.parse,os,time,sys
for n,(a,b,c,d,sr) in [(k,v) for k,v in json.load(open("box.json")).items() if k==sys.argv[1]]:
    k=2.5;f=f'photo-{n}.jpg'
    q=dict(bbox=f'{a},{b},{c},{d}',bboxSR=sr,imageSR=sr,size=f'{int((c-a)/k)},{int((d-b)/k)}',format='jpg',compressionQuality=85,bandIds='0,1,2',f='image')
    for u in('https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?',)*5:
        try:
            B=urllib.request.urlopen(u+urllib.parse.urlencode(q),timeout=170).read()
            if B[:2]!=b'\xff\xd8':raise Exception(B[:150])
            open(f,'wb').write(B);print(n,len(B));break
        except Exception as e:print(n,e);time.sleep(3)
