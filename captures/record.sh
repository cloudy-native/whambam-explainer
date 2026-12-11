#!/usr/bin/env bash
# Record every capture with vhs into captures/out/, then copy each into the episodes that use it.
# Needs the whambam repo built:  cd ~/source/whambam.dev && cargo build --release -p whambam -p test-utils
# usage: captures/record.sh [tape-name ...]      (default: all)
set -euo pipefail
cd "$(dirname "$0")"
REPO="${WHAMBAM_REPO:-$HOME/source/whambam.dev}"
export PATH="$REPO/target/release:$PATH"
command -v whambam demo-server >/dev/null
THEME="$(tr -d '\n' < theme.json)"
mkdir -p out
demo-server 8080 2>/dev/null & wave=$!
demo-server 8090 --stall 2>/dev/null & stall=$!
demo-server 8091 --ratelimit 2>/dev/null & rl=$!
demo-server 8093 --slowbody 2>/dev/null & sb=$!
trap 'kill $wave $stall $rl $sb 2>/dev/null || true' EXIT
sleep 1
tapes=("$@"); [ ${#tapes[@]} -gt 0 ] || tapes=(c1-dashboard c2-steer c3-stall c4-ci v-stall v-steer)
for t in "${tapes[@]}"; do
  { cat header.tape; echo "Set Theme $THEME"; cat "$t.tape"; } > "out/.$t.tape"
  echo "== $t"; vhs "out/.$t.tape"
done
copy() { mkdir -p "../episodes/$2/assets/media"; [ -f "out/$1.mp4" ] && cp "out/$1.mp4" "../episodes/$2/assets/media/"; }
for c in c1-dashboard c2-steer c3-stall c4-ci; do copy $c 01-whambam-explainer; done
copy v-stall 02-short-p99-lying
copy v-steer 03-short-find-the-knee
copy v-ratelimit 04-short-rate-limiter
copy v-coldstart 05-short-cold-start
copy v-slowbody 06-short-slow-body
copy v-regression 07-short-slower-code
copy v-demo 08-short-practice-server
echo "done: $(ls out/*.mp4 | wc -l | tr -d ' ') clips"
