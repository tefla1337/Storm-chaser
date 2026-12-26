cd /root/w; export NUMBA_NUM_THREADS=2
for x in "jackson 1,2" "altabird 3,3" "altabird 6,3" "jackson 3,1"; do set -- $x; python3 scripts/b1.py $1 $2 holdout >/dev/null 2>&1; done
while ! grep -q DONE log/all.txt; do sleep 4; done
for x in "altabird 3,3" "jackson 3,1" "jackson 1,2" "altabird 6,3"; do set -- $x; DEPTH=11 TH=4 python3 scripts/b2.py $1 $2 holdout 2>&1 | tail -1; python3 scripts/b3.py $1-${2/,/_}-h; done; echo HDONE
