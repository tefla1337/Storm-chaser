#!/bin/bash
# b.sh <page> [reps]: gesture and load scores on the three tuning maps, one map per core
for i in $(seq ${2:-3}); do for m in ${MAPS:-jackson steamboat abasin}; do timeout 85 node bench.js $1.html $m >> out/b-$1.jsonl & done; wait; done
python3 -I sum.py out/b-$1.jsonl
