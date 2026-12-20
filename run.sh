#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONHASHSEED=0 PYTHONUTF8=1
if [ "$#" -gt 0 ] && [ "$1" = audit ]; then "${PYTHON:-python3}" audit.py; exec "${PYTHON:-python3}" studies.py; fi
if [ ! -x .venv/bin/python ]; then
    for exe in "${PYTHON:-python3}" python3.14 python3.13 python3.12 "$HOME/miniconda3/bin/python3"; do
        if "$exe" -c 'import sys;assert sys.version_info >= (3,12)' 2>/dev/null; then
            "$exe" -m venv .venv
            break
        fi
    done
fi
if [ ! -x .venv/bin/python ]; then echo 'Install Python 3.12 or newer and set PYTHON' >&2; exit 2; fi
py=.venv/bin/python
"$py" -c 'import sys; assert sys.version_info >= (3,12), "Set PYTHON to Python 3.12 or newer"'
out="results/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p results
mkdir "$out"
if [ "${1:-all}" = micro ]; then
    "$py" fetch.py --micro
else
    "$py" fetch.py
    "$py" extra_inputs.py
fi
"$py" -m pip install --disable-pip-version-check -q -r requirements.txt
if [ "${1:-all}" = micro ]; then
    "$py" -c 'from extensions import *;controls(Path(sys.argv[1]))' "$out"
    cat "$out/micro.csv"
else
    "$py" measure.py "$out"
    "$py" reach.py "$out"
    "$py" compare.py "$out"
    "$py" extensions.py "$out"
    "$py" vm.py "$out"
    "$py" audit.py "$out"
    "$py" timed.py smells.py "$out"
    "$py" timed.py clones.py "$out"
    "$py" timed.py workflows.py "$out"
    "$py" bridge.py "$out"
    "$py" studies.py "$out"
fi
echo "Results in $out"
