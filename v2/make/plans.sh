#!/bin/sh
# Every mountain's ski day plan, from a folder that holds v2 or a built site:  v2/make/plans.sh SITE OUT
# Three at a time, each into OUT/<mountain>/. GitHub's machines are several times slower than a cloud container's. One that fails is named and the rest go on. plans.py then takes them in.
H=$(cd "$(dirname "$0")" && pwd); PORT=${PORT:-8210}; export PORT; mkdir -p "$2"; O=$(cd "$2" && pwd)
python3 -m http.server "$PORT" -d "$1" >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
printf '%s\n' ${ONLY:-alta winter-park highlands jackson a-basin steamboat snowbird copper} |
  xargs -P 3 -I{} sh -c 'mkdir -p "$1/$2"; timeout 480 node "$0/skiday.js" "$1/$2" "$2" || echo "::error::no new plan for $2"' "$H" "$O" {}
