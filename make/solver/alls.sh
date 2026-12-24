#!/bin/bash
# steadier settings, two at a time: alls.sh <cells> <mountain> <direction...>
C=$1; M=$2; shift 2; for a in $@; do echo $M $a $C; done | xargs -P 2 -L 1 bash -c 'D=/tmp/w/of/o/$0-$2s/$1; /tmp/w/of/moms.sh $0 $1 $2 2 500 | grep exit; python3 /tmp/w/of/grid.py $D && cp $D/NINJAFOAM*/output.raw $D/ && rm -rf $D/NINJAFOAM*'
