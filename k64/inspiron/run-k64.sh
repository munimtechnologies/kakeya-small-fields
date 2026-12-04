#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.
# k64 on a Linux machine, user level, no sudo: is there a 47-point Kakeya set in F_5^3?
# Waits for the k63 solver unit on the same machine to finish, fetches the four modules from
# the public repo, uses PyPy (installed by uv, user level) if it can, else CPython, runs the
# controls and then all 432 units (20 cells), resumable.  Start it with
#   systemd-run --user --collect --unit=mv2-k64 -p CPUWeight=1 -p MemoryMax=4G sh run-k64.sh
# Output in $BASE/k64-out: progress.log, run.log, controls.json, units/*.json, summary.json,
# done.txt (only when finished or failed; a time-limit pause exits 4 without it, so starting
# the unit again resumes).
BASE="${MV2_K64_BASE:-$HOME/mv2-kakeya}"
CODE="$BASE/k64-code"
OUT="$BASE/k64-out"
HOURS="${MV2_K64_HOURS:-96}"
WORKERS="${MV2_K64_WORKERS:-4}"
CELLS="${MV2_K64_CELLS:-}"
RAWB=https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main
mkdir -p "$OUT" "$CODE/k52" "$CODE/k58" "$CODE/k60" "$CODE/k64"
LOG="$OUT/progress.log"
say() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" >> "$LOG"; }
finish() { say "END rc=$1 stage=$2"; echo "rc=$1 stage=$2 at=$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$OUT/done.txt"; exit "$1"; }
[ -f "$OUT/done.txt" ] && { echo "already done: $(cat "$OUT/done.txt")"; exit 0; }
say "START k64 hours=$HOURS workers=$WORKERS cells=${CELLS:-all}"
n=0
while systemctl --user is-active --quiet mv2-k63 2>/dev/null; do
  [ "$n" -eq 0 ] && say "waiting for mv2-k63 to finish"
  n=$((n + 1))
  sleep 300
done
for f in k52/indep52.py k58/kak58.py k60/kak60.py k64/kak64.py; do
  curl -fsSL -o "$CODE/$f" "$RAWB/$f" || finish 10 "fetch-$f"
  say "$f sha256 $(sha256sum "$CODE/$f" | cut -c1-64)"
done
UV=""
for c in uv "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv" "$HOME/mv2-hydride/uvbin/uv" "$BASE/uvbin/uv"; do
  if command -v "$c" >/dev/null 2>&1; then UV="$c"; break; fi
done
PY=""
if [ -n "$UV" ]; then
  "$UV" python install pypy@3.10 >> "$LOG" 2>&1 && PY="$("$UV" python find pypy@3.10 2>> "$LOG")"
fi
if [ -z "$PY" ] || ! "$PY" -c 'import multiprocessing' >/dev/null 2>&1; then
  say "PyPy not available; using CPython"
  if [ -x "$BASE/venv/bin/python" ]; then PY="$BASE/venv/bin/python"; else PY="$(command -v python3)"; fi
fi
[ -n "$PY" ] || finish 20 python
say "python: $PY $("$PY" -c 'import sys; print(sys.implementation.name, sys.version.split()[0])' 2>&1)"
cd "$CODE/k64" || finish 21 cd
if [ -n "$CELLS" ]; then
  "$PY" -u kak64.py --out "$OUT" --workers "$WORKERS" --hours "$HOURS" --cells "$CELLS" >> "$LOG" 2>&1
else
  "$PY" -u kak64.py --out "$OUT" --workers "$WORKERS" --hours "$HOURS" >> "$LOG" 2>&1
fi
rc=$?
if [ "$rc" -eq 4 ]; then
  say "PAUSED: time limit reached with units left; start the unit again to resume"
  exit 4
fi
[ "$rc" -eq 0 ] || finish "$rc" run
finish 0 done
