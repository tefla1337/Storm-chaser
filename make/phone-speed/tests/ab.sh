#!/bin/bash
# ab.sh <A> <B> [reps]: the two pages take turns on each map, one map per core; prints B against A
D=out/ab-$1-$2-$(date +%s); mkdir -p $D
for i in $(seq ${3:-3}); do for m in ${MAPS:-jackson steamboat abasin}; do (for g in $([ $((i%2)) = 1 ] && echo $1 $2 || echo $2 $1); do timeout 75 node bench.js $g.html $m >> $D/$g.jsonl; done) & done; wait; done
python3 -I ab.py $D/$1.jsonl $D/$2.jsonl
