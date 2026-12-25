# put moved run lines into the page's data. applyruns.py <data.json in> <data.json out> <map>...
import json,sys
d=json.load(open(sys.argv[1]))
for m in sys.argv[3:]:
    n=json.load(open(f'/root/w/runs/{m}.json'))
    for k,p in n.items():d[m]['runs'][int(k)][1]=p
    print(m,len(n))
json.dump(d,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
