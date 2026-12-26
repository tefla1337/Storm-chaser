# depths.sh <map>:<state>... : draw each at three light hours and cloudy (HRS to change), 4 at a time, then join edges and add half-meter pieces. Into dd/<map>-<state>/
DQ=/tmp/dq.$$; cd /root/w; export OMP_NUM_THREADS=1 HRS=${HRS:-10,12,15}
for a in "$@"; do m=${a%:*}; v=${a#*:}; mkdir -p dd/$m-$v; python3 -c "
import json,sys;q=[f'{x[0]},{x[1]}' for x in json.load(open('/root/w/sm/maps/$m-tiles.json'))['t']]
for k in range(0,len(q),3):print('$m','$v',' '.join(q[k:k+3]))"; done > $DQ
xargs -P ${PN:-4} -L1 bash -c 'm=$0; v=$1; shift 1; STATE=$v OUT=dd/$m-$v KEEP=/root/w/sm/maps python3 src/light12.py $m $@ >> dd/log-$m-$v.txt 2>&1' < $DQ
for a in "$@"; do m=${a%:*}; v=${a#*:}; F=dd/$m-$v; [ $(ls $F/*x.json | wc -l) = $(python3 -c "import json;print(len(json.load(open('/root/w/sm/maps/$m-tiles.json'))['t']))") ] || { echo $m $v SQUARES MISSING; continue; }
python3 - $m $F <<'P'
import json,glob,sys
m,F=sys.argv[1:];t=[json.load(open(f)) for f in glob.glob(f'{F}/{m}-*x.json')];t.sort(key=lambda q:(q['j'],q['i']));json.dump(dict(sn=round(t[0]['sn'],2),t=[[q['i'],q['j'],q['w'],q['h'],q['lo'],q['r'] or 0] for q in t]),open(f'{F}/{m}-tiles.json','w'),separators=(',',':'))
P
python3 src/stitch.py $m $F; for k in 0 1 2 3; do echo $m $v $k 4; done | xargs -P 4 -L1 python3 src/fine12.py > dd/fine-$m-$v.txt 2>&1
python3 - $m $F <<'P'
import sys,glob,json,re
m,F=sys.argv[1:];json.dump({re.search(r'-f(\d+_\d+)',f)[1]:json.load(open(f)) for f in sorted(glob.glob(f'{F}/{m}-f[0-9]*.json'))},open(f'{F}/{m}-fine.json','w'),separators=(',',':'))
P
n=jv/$m-$v; rm -rf $n; mkdir -p $n; ln -s /root/w/$F $n/maps; ln -s $(readlink -f sm)/make $n/make
SM=/root/w/$n/ python3 sm/make/look/desktop/join.py $n/maps $m; SM=/root/w/$n/ python3 sm/make/look/desktop/edge.py $n/maps $m | cut -c1-200
du -sm $F; done
