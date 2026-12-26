# every light hour for one depth, for the live page. full.sh <version> <inches>
cd /root/w; python3 -c "
import json;t=json.load(open('/root/w/sm/maps/altabird-tiles.json'))['t'];q=[f'{x[0]},{x[1]}' for x in t]
for k in range(4):print(' '.join(q[k::4]))" | xargs -P 4 -L1 env AGAIN=1 HRS=10,12,15 IN=$2 OUT=dep-$1 KEEP=/root/w/sm/maps python3 src/light11.py altabird >/dev/null 2>/tmp/full-$1.err; tail -n1 /tmp/full-$1.err
