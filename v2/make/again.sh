#!/bin/sh
# v2 with its maps, made again on the newest forecast:  v2/make/again.sh WORK MAPS [NEWER]
#   WORK   a folder that doesn't exist yet: gets site/ (branch `site` as it is now), maps/, app/ (everything together, to serve) and, with NEWER, maps-new/
#   MAPS   folder maps/ of branch `storm-maps`
#   NEWER  a folder of map files not on that branch yet, laid over it. The plans are drawn from maps/: they come out the same
# Then look at it (serve WORK/app), read the plans it printed, and pack: see README.md.
set -e
H=$(cd "$(dirname "$0")" && pwd); V=$(dirname "$H"); PORT=${PORT:-8210}
mkdir "$1"; W=$(cd "$1" && pwd); M=$(cd "$2" && pwd); N=${3:+$(cd "$3" && pwd)}
cd "$V/.."; git fetch -q origin +site:refs/remotes/origin/site; mkdir "$W/site"; git archive origin/site data assets | tar x -C "$W/site"
curl -sf -m 30 https://tefla1337.github.io/Storm-chaser/maps/status.json -o "$W/site/data/status.json" || echo "no status.json: the plans go by the morning readings alone"
python3 "$H/snapshot.py" "$W/site/data" --storms
lay() { # lay TO [NEWER]: links to every map file, and our own copies of the two that get written to
  cp -rs "$M" "$W/$1"; [ -z "$2" ] || cp -rsf "$2/." "$W/$1/"
  for f in data.json index.html; do cp --remove-destination "$(readlink -f "$W/$1/$f")" "$W/$1/$f"; done
  python3 "$H/readings.py" "$W/site/data" "$W/$1" >/dev/null; python3 "$H/stage.py" "$W/$1" "$W/$1/stage.html"
}
lay maps; [ -z "$N" ] || lay maps-new "$N"
mkdir "$W/app"; ln -s "$V"/* "$W/app/"; rm "$W/app/assets"; cp -rs "$W/site/assets" "$W/app/assets"; ln -sf "$V"/assets/* "$W/app/assets/"; ln -s "$W/site/data" "$W/app/data"; ln -s "$W/maps" "$W/app/maps"
python3 -m http.server "$PORT" -d "$W/app" >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
P=""; for i in "1 alta winter-park highlands" "2 jackson a-basin steamboat" "3 snowbird copper"; do set -- $i; n=$1; shift
  PORT=$PORT node "$H/skiday.js" "$W/plans-$n" "$@" & P="$P $!"; done
for p in $P; do wait "$p"; done
python3 "$H/plans.py" "$W/plans-1" "$W/plans-2" "$W/plans-3"
[ -z "$N" ] || ln -sfn "$W/maps-new" "$W/app/maps"
