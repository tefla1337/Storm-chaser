import urllib.request,re,json,math,concurrent.futures as cf
H='https://prd-tnm.s3.amazonaws.com/'
def ls(p,delim='/'):
    o=[];t=''
    while 1:
        x=urllib.request.urlopen(H+'?list-type=2&prefix='+p+('&delimiter='+delim if delim else '')+('&continuation-token='+urllib.parse.quote(t) if t else ''),timeout=30).read().decode()
        o+=re.findall(r'<Prefix>([^<]+)</Prefix>',x)[1:] if delim else re.findall(r'<Key>([^<]+)</Key><LastModified>[^<]*</LastModified>.*?<Size>(\d+)</Size>',x)
        m=re.search(r'<NextContinuationToken>([^<]+)<',x)
        if not m:return o
        t=m.group(1)
import urllib.parse
P=[p for p in ls('StagedProducts/Elevation/1m/Projects/') if re.search('/(CO|UT|WY|NV)_',p)];print(len(P))
B=json.load(open('box.json'));N={}
for n,(a,b,c,d,sr) in B.items():
    for i in range(int(a//10000),int(c//10000)+1):
        for j in range(math.ceil(b/10000),math.ceil(d/10000)+1):N.setdefault((sr-26900,f'x{i}y{j}'),[]).append(n)
def f(p):
    out=[]
    try:
        for k,s in ls(p+'TIFF/',''):
            m=re.search(r'_(1[23])_(x\d+y\d+)_',k)
            if m and (int(m[1]),m[2]) in N:out.append((k,int(s)))
    except Exception as e:print(p,e)
    return out
R={}
with cf.ThreadPoolExecutor(12) as q:
    for o in q.map(f,P):
        for k,s in o:
            m=re.search(r'_(1[23])_(x\d+y\d+)_',k)
            for n in N[(int(m[1]),m[2])]:R.setdefault(n,[]).append((m[2],k.split('/')[4],round(s/1e6),k))
for n in B:print(n,'need',[t for (z,t),v in N.items() if n in v],[r[:3] for r in sorted(R.get(n,[]))])
json.dump(R,open('s3.json','w'))
