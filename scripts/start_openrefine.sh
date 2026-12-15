#!/usr/bin/env bash
# start_openrefine.sh -- start a local OpenRefine 3.10 server for step 04 and wait until it answers.
# Uses the `refine` launcher installed by environment.yml (conda package openrefine).
# Usage: bash scripts/start_openrefine.sh        (stop it later with: kill $(cat .openrefine.pid))
set -euo pipefail
PORT="${OPENREFINE_PORT:-3333}"
WORKDIR="${OPENREFINE_WORKDIR:-$PWD/.openrefine-workspace}"
mkdir -p "$WORKDIR"
if curl -s --noproxy '*' "http://127.0.0.1:$PORT/command/core/get-version" >/dev/null 2>&1; then
  echo "OpenRefine already running on port $PORT"; exit 0
fi
refine -i 127.0.0.1 -p "$PORT" -d "$WORKDIR" -m 2048M > "$WORKDIR/server.log" 2>&1 &
echo $! > .openrefine.pid
for i in $(seq 1 90); do
  if curl -s --noproxy '*' "http://127.0.0.1:$PORT/command/core/get-version" >/dev/null 2>&1; then
    echo "OpenRefine $(curl -s --noproxy '*' http://127.0.0.1:$PORT/command/core/get-version) is up on port $PORT"
    exit 0
  fi
  sleep 2
done
echo "OpenRefine did not start; see $WORKDIR/server.log" >&2; exit 1
