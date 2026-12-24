#!/bin/bash
# eight directions at each mountain given, two runs at a time with two threads each: all.sh <cells> <mountain...>
C=$1; shift; for m in $@; do for a in 0.0 45.0 90.0 135.0 180.0 225.0 270.0 315.0; do ls /tmp/w/of/o/$m-$C/$a/output.raw >/dev/null 2>&1 || echo $m $a $C; done; done | xargs -P 2 -L 1 bash -c '/tmp/w/of/mom.sh $0 $1 $2 2 300 | grep exit; python3 /tmp/w/of/grid.py /tmp/w/of/o/$0-$2/$1 && cp /tmp/w/of/o/$0-$2/$1/NINJAFOAM*/output.raw /tmp/w/of/o/$0-$2/$1/ && rm -rf /tmp/w/of/o/$0-$2/$1/NINJAFOAM*'
