#!/usr/bin/env bash
# Check out a generated data branch (flow, obs, plumes, climo) into a folder before a workflow publishes it.
# Usage: pipeline/checkout_branch.sh <repo url> <branch> <dir>
#
# The data workflows publish one force-pushed commit built from that folder, so the folder must hold
# what the branch already has. Before Dec 14 2026 each workflow ran `git clone ... || start empty`:
# the fallback was meant for a branch's first run, but any failed clone took it, and the publish that
# followed would have replaced the branch with only that run's files (7 days of model runs, the
# publish-time history, 30 days of obs, the score ledgers; no history to restore from).
# Now: start empty only when the remote answers and says the branch isn't there. Anything else exits
# non-zero, which stops the job before its publish step.
set -euo pipefail
repo="${1:?usage: checkout_branch.sh <repo url> <branch> <dir>}"
branch="${2:?branch}"
dir="${3:?dir}"

rc=0
git ls-remote --exit-code --heads "$repo" "refs/heads/$branch" >/dev/null 2>&1 || rc=$?
if [ "$rc" -eq 0 ]; then
  # One retry: a clone that fails twice fails the job (the next scheduled check tries again).
  git clone -q --depth 1 --branch "$branch" "$repo" "$dir" \
    || { rm -rf "$dir"; sleep "${CHECKOUT_RETRY_S:-20}"; git clone -q --depth 1 --branch "$branch" "$repo" "$dir"; }
elif [ "$rc" -eq 2 ]; then
  # git ls-remote --exit-code: 2 = the remote answered and has no such branch. First run.
  mkdir -p "$dir"
  git -C "$dir" init -q -b "$branch"
  echo "checkout_branch: $branch does not exist yet; starting it"
else
  echo "::error::checkout_branch: could not read $branch (git ls-remote exit $rc); stopping before publish"
  exit 1
fi
