import sys, re, time, urllib.request, urllib.parse
def ls(bucket, prefix='', delim='/', maxpages=50):
    out_p, out_k = [], []
    tok = None
    for _ in range(maxpages):
        q = {'list-type':'2','prefix':prefix}
        if delim: q['delimiter']=delim
        if tok: q['continuation-token']=tok
        url=f'https://{bucket}.s3.amazonaws.com/?'+urllib.parse.urlencode(q)
        t=urllib.request.urlopen(url,timeout=60).read().decode()
        out_p += re.findall(r'<Prefix>(.*?)</Prefix>', t)[1:] if delim else []
        out_k += re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)</Size>', t, re.S)
        m=re.search(r'<NextContinuationToken>(.*?)</NextContinuationToken>',t)
        time.sleep(0.3)
        if not m: break
        tok=m.group(1)
    return out_p, out_k
if __name__=='__main__':
    b,p=sys.argv[1],sys.argv[2]; d='/' if len(sys.argv)<4 else (sys.argv[3] if sys.argv[3]!='none' else None)
    P,K=ls(b,p,d)
    for x in P: print('P',x)
    for k,s in K: print('K',s,k)
