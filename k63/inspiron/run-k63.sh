#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.
# k63 on a Linux machine, user level, no sudo: fetch cpsat63.py from the public repo, make a
# Python 3.12 environment with OR-Tools, run the F_3^2 control, then the F_5^3 search for a
# Kakeya set with at most MAXSIZE points.  Start it with
#   systemd-run --user --collect --unit=mv2-k63 -p CPUWeight=1 -p MemoryMax=3G sh run-k63.sh
# Everything goes to $BASE/k63-out (progress.log, solutions.jsonl, best.json, done.json, done.txt).
BASE="${MV2_K63_BASE:-$HOME/mv2-kakeya}"
OUT="$BASE/k63-out"
SECONDS_LIMIT="${MV2_K63_SECONDS:-43200}"
WORKERS="${MV2_K63_WORKERS:-4}"
MAXSIZE="${MV2_K63_MAXSIZE:-0}"   # 0 = no cap: minimise and log every improvement
RAW=https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/k63/cpsat63.py
mkdir -p "$OUT"
LOG="$OUT/progress.log"
say() { echo "$(date -u +%H:%M:%SZ) $*" >> "$LOG"; }
finish() { say "END rc=$1 stage=$2"; echo "rc=$1 stage=$2" > "$OUT/done.txt"; exit "$1"; }
[ -f "$OUT/done.txt" ] && { echo "already done: $(cat "$OUT/done.txt")"; exit 0; }
say "START k63 max-size=$MAXSIZE seconds=$SECONDS_LIMIT workers=$WORKERS"
curl -fsSL -o "$BASE/cpsat63.py" "$RAW" || finish 10 fetch
say "cpsat63.py sha256 $(sha256sum "$BASE/cpsat63.py" | cut -c1-64)"
UV=""
for c in uv "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv" "$HOME/mv2-hydride/uvbin/uv" "$BASE/uvbin/uv"; do
  if command -v "$c" >/dev/null 2>&1; then UV="$c"; break; fi
done
if [ -z "$UV" ]; then
  say "installing uv (user level) into $BASE/uvbin"
  curl -LsSf https://astral.sh/uv/install.sh \
    | env UV_INSTALL_DIR="$BASE/uvbin" UV_NO_MODIFY_PATH=1 sh >> "$LOG" 2>&1 || finish 20 uv-install
  UV="$BASE/uvbin/uv"
fi
VENV="$BASE/venv"
if [ ! -x "$VENV/bin/python" ]; then
  "$UV" venv --python 3.12 "$VENV" >> "$LOG" 2>&1 || finish 21 venv
fi
PY="$VENV/bin/python"
"$UV" pip install --python "$PY" -q "ortools<10" >> "$LOG" 2>&1 || finish 22 ortools
say "ortools $("$PY" -c 'import ortools; print(ortools.__version__)' 2>&1)"
cd "$BASE" || finish 23 cd
"$PY" cpsat63.py --control --workers 2 --out "$OUT/control" >> "$LOG" 2>&1 || finish 30 control
say "control ok; starting F_5^3 search"
"$PY" cpsat63.py --q 5 --n 3 --max-size "$MAXSIZE" --seconds "$SECONDS_LIMIT" \
  --workers "$WORKERS" --out "$OUT" >> "$LOG" 2>&1 || finish 40 search
finish 0 done
