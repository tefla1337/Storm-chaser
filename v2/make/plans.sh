#!/bin/sh
# Every mountain's ski day plan, from a folder that holds v2 or a built site:  v2/make/plans.sh SITE OUT
# Two at a time, each into OUT/<mountain>/. GitHub's machines are several times slower than a cloud container's, and now and then one mountain's picture isn't drawn in its two minutes
# (Steamboat, Dec 29 2026, the seven others fine). So one that fails gets one more try, by itself, after the rest, unless 25 minutes are gone: app_plans.yml stops this step at 35.
# One that fails again is named and the rest go on. plans.py then takes them in.
H=$(cd "$(dirname "$0")" && pwd); PORT=${PORT:-8210}; export PORT; mkdir -p "$2"; O=$(cd "$2" && pwd); FAILED=$(mktemp); START=$(date +%s)
python3 -m http.server "$PORT" -d "$1" >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
make() { xargs -P "$1" -I{} sh -c 'mkdir -p "$1/$2"; timeout 480 node "$0/skiday.js" "$1/$2" "$2" || echo "$2" >> "$3"' "$H" "$O" {} "$FAILED"; }
printf '%s\n' ${ONLY:-alta winter-park highlands jackson a-basin steamboat snowbird copper} | make 2
for m in $(cat "$FAILED"); do
  if [ $(($(date +%s) - START)) -lt "${AGAIN:-1500}" ]; then
    echo "$m: one more try, by itself"
    : > "$FAILED"
    echo "$m" | make 1
    [ -s "$FAILED" ] || continue
  fi
  echo "::error::no new plan for $m"
done
