#!/bin/sh
# Full 2024-2026 walk-forward for every fix (independent mode, QB exits off) + the anchored reference.
cd "$(dirname "$0")/.."
export PYTHONPATH=src
PY=.venv/Scripts/python
run() { $PY diagnostics/fix_backtest.py run --tag "$1" "${@:2}" --workers 2 2>&1 | grep -E "saved|Error|Traceback"; }
# base and anchored finished in the first pass (fix_base.parquet, fix_anchored.parquet)

for f in shrink pass_volume qb_rush practice role_shift low_tail pace; do run $f --fixes $f; done
# slates after the backtests (book used only for comparison)
for f in none shrink pass_volume qb_rush practice role_shift low_tail pace; do
  t=$f; [ $f = none ] && t=base
  $PY diagnostics/fix_backtest.py slate --fixes $f --tag $t 2>&1 | grep -E "saved|Error|Traceback"
done
echo ALL_DONE
