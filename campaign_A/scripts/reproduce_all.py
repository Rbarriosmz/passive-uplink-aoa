# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Runs every figure and table script of Campaign A and prints one summary line per script. [rbm]

  python scripts/reproduce_all.py               the figures of the paper (published dataset)
  python scripts/reproduce_all.py --corrected   the same figures with data/corrections.csv applied
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ['fig3_indoor_error', 'fig4_outdoor_error', 'tables_iv_v', 'fig5_multiue', 'fig6_precision_vs_sinr', 'fig7_range']
flag = ['--corrected'] if '--corrected' in sys.argv else []
summary = []
for s in SCRIPTS:
    p = subprocess.run([sys.executable, os.path.join(HERE, f'{s}.py')] + flag, capture_output=True, text=True, cwd=HERE)
    print(p.stdout, end='')
    if p.returncode:
        print(p.stderr); summary.append((s, 'ERROR'))
        continue
    last = [l.strip() for l in p.stdout.splitlines() if 'checks passed' in l]
    summary.append((s, last[-1] if last else 'done'))
print('\nSummary')
for s, r in summary:
    print(f'   {s:<26s} {r}')
