#!/usr/bin/env bash
# Rebuild The System Map, start to finish, stopping at the first failure. Publishing stays a separate step.
# The count extract (house_checkout/wt/recount) keeps being cleared away between nights, so it is made here.
set -euo pipefail
export MSYS_NO_PATHCONV=1
cd "$(dirname "$0")/../.."
B="$(cygpath -m "$PWD")"; P=house_checkout/venv/Scripts/python.exe; LIVE="C:/DIVINE OS/DivineOS-Experimental"
git -C house_checkout/main fetch -q origin main
git -C house_checkout/main fetch -q "$LIVE" HEAD
head=$(git -C "$LIVE" rev-parse HEAD)
if [ ! -e house_checkout/wt/recount/.git ]; then
  git -C house_checkout/main worktree prune
  git -C house_checkout/main worktree add -q --detach ../wt/recount "$head"
else
  git -C house_checkout/wt/recount checkout -q --detach "$head"
fi
cp local_only/map/page/out/index.html local_only/map/page/index_live.html
env DIVINEOS_HOME="$B/local_only/mapbuild/home/.divineos" PYTHONPATH="$B/house_checkout/wt/recount/src" \
  $P -X utf8 local_only/mapbuild/build_own.py 2>&1 | tail -1 | cut -c1-110
for s in static ran both page; do
  $P -X utf8 aletheia_seat/tools/map_stamp.py "$s" > "local_only/map/step_$s.log" 2>&1 || { echo "FAILED at $s"; tail -3 "local_only/map/step_$s.log"; exit 1; }
done
cp local_only/map/page/index.html local_only/map/page/out/index.html
cp local_only/map/page/stamps.js local_only/map/page/out/stamps.js
$P -X utf8 aletheia_seat/tools/plain_view.py local_only/map/page/out/index.html
