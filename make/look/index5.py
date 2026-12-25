# list of a map's finished squares for the page. index5.py <map> <folder>
import glob,json,sys
m,o=sys.argv[1:];t=[json.load(open(f)) for f in glob.glob(f'/root/w/tiles6/{m}-t*-x.json')];t.sort(key=lambda q:(q['j'],q['i']));json.dump(dict(sn=t[0]['sn'],t=[[q['i'],q['j'],q['w'],q['h'],q['lo'],q['r'] or 0] for q in t]),open(f'{o}/{m}-tiles.json','w'),separators=(',',':'));print(m,len(t),'squares',sum(q['kb'] for q in t)//1000,'MB')
