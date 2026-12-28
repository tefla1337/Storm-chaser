#!/usr/bin/env bash
# The storm maps for the site build (app.yml): fetched with limits and retries, with the last good copy to fall back on.
#   storm_maps.sh get <repo url> <dir>    leaves the branch's maps/ in <dir>, with the commit in version.txt. <dir> may already hold an earlier build's copy.
#                                         Says new=true (fetched) or old=true (the branch couldn't be had, the earlier copy stays) in $GITHUB_OUTPUT.
#   storm_maps.sh hold <site>             exits 1 when <site> has no storm maps and what is online has them and is under 2 hours old: better an older forecast with its maps.
#                                         What is online says in its commit subject when it has none ("no storm maps", app.yml's publish step): then there is nothing to keep up.
# Why (Dec 28 2026, twice): main's checkout had fetched other branches with --filter=blob:none, which git then uses for every later fetch from that remote. The maps'
# branch came without its files, and `git archive` fetched 4,711 of them with no limit of its own: it hung, and the site went out with no maps. So: a clone of its own.
set -euo pipefail
out="${GITHUB_OUTPUT:-/dev/null}"
case "${1:-}" in
get)
  repo="${2:?repo url}"; dir="${3:?dir}"
  want=$(timeout -k 5 30 git ls-remote "$repo" refs/heads/storm-maps | cut -f1) || want=""
  have=$(cat "$dir/version.txt" 2>/dev/null || true)
  if [ -n "$want" ] && [ "$want" = "$have" ] && [ -s "$dir/index.html" ]; then echo "storm maps $have: already here"; exit 0; fi
  for try in 1 2 3; do
    rm -rf "$dir.try"
    if timeout -k 10 "${TRY_S:-90}" git clone -q --depth 1 --single-branch --branch storm-maps "$repo" "$dir.try" && [ -s "$dir.try/maps/index.html" ]; then
      git -C "$dir.try" rev-parse HEAD > "$dir.try/maps/version.txt"
      rm -rf "$dir"; mv "$dir.try/maps" "$dir"; rm -rf "$dir.try"
      echo "storm maps $(cat "$dir/version.txt"): fetched"; echo "new=true" >> "$out"
      exit 0
    fi
    echo "::warning::storm maps: try $try failed or hung"; sleep "${WAIT_S:-5}"
  done
  rm -rf "$dir.try"
  [ -s "$dir/index.html" ] || { echo "::error::no storm maps: the branch couldn't be fetched and there is no earlier copy"; exit 1; }
  echo "::warning::storm maps: kept the earlier copy, $have"; echo "old=true" >> "$out"
  ;;
hold)
  site="${2:?site}"
  [ ! -s "$site/maps/index.html" ] || exit 0
  case "$(git -C "$site" log -1 --format=%s 2>/dev/null)" in *"no storm maps"*) echo "::warning::no storm maps, and none online either: publishing without them"; exit 0 ;; esac
  age=$(( ($(date +%s) - $(git -C "$site" log -1 --format=%ct 2>/dev/null || echo 0)) / 60 ))
  if [ "$age" -lt 120 ]; then echo "::error::no storm maps in this build, so it isn't published: the site from $age minutes ago stays up, with its maps"; exit 1; fi
  echo "::warning::no storm maps, but what is online is $age minutes old: publishing without them"
  ;;
*) echo "usage: storm_maps.sh get <repo url> <dir> | hold <site>"; exit 2 ;;
esac
