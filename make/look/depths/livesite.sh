# the live maps folder with the depth files in it, as it would be after the push. livesite.sh <page>
cd /root/w; rm -rf live; mkdir live; cp -al $(readlink -f sm)/maps live/maps; M=live/maps; rm $M/altabird-t*-h.png $M/altabird-t*-rock.webp $M/altabird-t*-lit-*.webp $M/altabird-t*-fine.webp $M/altabird-tiles.json $M/altabird-fine.json $M/altabird-h.png $M/altabird-h.bin $M/altabird-lit-*.webp $M/index.html
put(){ mkdir -p $2; for f in dep-$1/altabird-t*_*-*.*; do case $f in *-x.json) ;; *-lit-[89].webp|*-lit-1[134].webp) [ -z "$3" ] && cp $f $2/;; *) cp $f $2/;; esac; done; cp dep-$1/altabird-tiles.json $2/; python3 - $1 $2 <<'P'
import sys,glob,json,re
v,d=sys.argv[1:];json.dump({re.search(r'-f(\d+_\d+)',f)[1]:json.load(open(f)) for f in sorted(glob.glob(f'/root/w/dep-{v}/altabird-f*.json'))},open(f'/root/w/{d}/altabird-fine.json','w'),separators=(',',':'))
P
}
put avg $M; put early $M/altabird-d16 x; put now $M/altabird-d35 x; put rec $M/altabird-d199 x
cp src/altabird-h-lake.png $M/altabird-h.png; cp src/lake/altabird-lit-*.webp $M/; cp src/depths.json $M/; cp $1 $M/index.html
du -sm live/maps $M/altabird-d*; find live/maps -type f | wc -l
# packed heights, as the page reads them
rm -rf pk; mkdir pk; cp $M/altabird-h.png pk/; T=$(ls sm/maps/altabird-trees.bin sm/make/altabird-trees.bin 2>/dev/null | head -1); [ -n "$T" ] && cp $T pk/ && python3 sm/make/phone-speed/pack.py pk && cp pk/altabird-h.bin $M/ && cmp pk/altabird-tr.bin $M/altabird-tr.bin && echo trees same
# half-meter pieces: neighbours meet, each depth on its own heights
for v in "" d16 d35 d199; do n=jv/n$v; rm -rf $n; mkdir -p $n; ln -s /root/w/live/maps${v:+/altabird-$v} $n/maps; ln -s $(readlink -f sm)/make $n/make; done
for v in "" d16 d35 d199; do (SM=/root/w/jv/n$v/ python3 sm/make/look/desktop/join.py jv/n$v/maps altabird; SM=/root/w/jv/n$v/ python3 sm/make/look/desktop/edge.py jv/n$v/maps altabird) 2>&1 | tail -3 & done; wait
