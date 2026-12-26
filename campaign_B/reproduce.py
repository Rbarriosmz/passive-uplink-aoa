# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Reproduces the four-port MUSIC results of the paper from the compact data set. [rbm]

Run:  python reproduce.py
It prints four checks and ends with exit code 0 only if all of them pass.
  1. Synthetic self-test: a simulated source at a known angle is recovered.
  2. The angle of each of the 49 captures equals the angle of the authors' analysis.
  3. The closed form equals a grid search over the MUSIC pseudo-spectrum.
  4. RMS error on the 47 static LoS set-points, and RMS error against the SRS sub-band width.
"""
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from music4 import HERE, K_DEG, SIGN, TARE, music_angles, music_grid, whiten

ok_all = True


def check(name, value, limit):
    global ok_all
    good = value < limit; ok_all &= good
    print(f"   {'PASS' if good else 'FAIL'}  {name}: {value:.2e} (limit {limit:.0e})")


# ------------------------------------------------------------------ 1. synthetic self-test
print('1. Synthetic self-test')
rng = np.random.default_rng(1)
th0 = rng.uniform(-14, 14, 200); Q = []
for t in th0:
    p = rng.normal(size=2) + 1j * rng.normal(size=2)                           # unknown polarisation of the source
    g = np.exp(-1j * math.radians(SIGN * K_DEG * math.sin(math.radians(t))))     # column 2 against column 1
    a = np.r_[p, g * p * np.exp(1j * np.radians([TARE['02'], TARE['13']]))]      # hardware phase of each pair
    Q.append(np.outer(a, np.conj(a)) + 0.01 * np.eye(4))
check('max |estimate - true| (deg)', np.abs(music_angles(np.array(Q)) - th0).max(), 1e-6)

# ------------------------------------------------------------------ data
D = np.load(os.path.join(HERE, 'data', 'captures.npz'))
S = list(csv.DictReader(open(os.path.join(HERE, 'data', 'setpoints.csv'))))
assert [r['key'] for r in S] == list(D['key'])
theta = np.array([float(r['theta_true_deg']) for r in S])
ref = np.array([float(r['theta_music_paper_deg']) for r in S])
use = np.array([r['in_47_paper'] == 'True' for r in S])
Qc = np.stack([whiten(R, w) for R, w in zip(D['R'], D['noise'])])
E = json.load(open(os.path.join(HERE, 'expected.json')))

# ------------------------------------------------------------------ 2. same angles as the authors
print('2. Angle of the 49 captures against the authors\' analysis')
est = music_angles(Qc)
check('max |difference| (deg)', np.abs(est - ref).max(), 2e-3)                 # the reference is stored with 4 decimals

# ------------------------------------------------------------------ 3. closed form against grid MUSIC
print('3. Closed form against grid-search MUSIC (step 0.001 deg)')
check('max |difference| (deg)', np.abs(est - music_grid(Qc)).max(), 2e-3)

# ------------------------------------------------------------------ 4. results of the paper
print('4. Results on the 47 static LoS set-points')
err = est[use] - theta[use]
rms = float(np.sqrt(np.mean(err ** 2))); bias = float(np.mean(err))
print(f"   set-points {int(use.sum())}, RMS {rms:.4f} deg, bias {bias:+.4f} deg")
check('|RMS - expected| (deg)', abs(rms - E['rms_deg']), 1e-6)
check('|bias - expected| (deg)', abs(bias - E['bias_deg']), 1e-6)
ok_all &= int(use.sum()) == E['n_setpoints']

print('   RMS error against SRS sub-band width (time-averaged channel, RE 0 left out)')
rows = []
for x in E['subband']:
    wd = x['re']; mse = []
    for Hm, w, t in zip(D['Hm'][use], D['noise'][use], theta[use]):
        Qs = np.stack([whiten(Hm[:, i:i + wd] @ np.conj(Hm[:, i:i + wd]).T, w) for i in range(1, 120 - wd + 1, max(1, wd // 2))])
        mse.append(np.mean((music_angles(Qs) - t) ** 2))
    r = float(np.sqrt(np.mean(mse))); rows.append((wd, x['mhz'], r, x['rms_deg']))
    print(f"   {wd:4d} RE  {x['mhz']:6.2f} MHz  RMS {r:.4f} deg  (expected {x['rms_deg']:.4f})")
check('max |RMS - expected| over the 7 widths (deg)', max(abs(r[2] - r[3]) for r in rows), 1e-6)

out = dict(n_setpoints=int(use.sum()), rms_deg=rms, bias_deg=bias, subband=[dict(re=a, mhz=b, rms_deg=c) for a, b, c, _ in rows],
           per_setpoint=[dict(key=r['key'], theta_true_deg=float(t), theta_music_deg=float(e)) for r, t, e, u in zip(S, theta, est, use) if u])
json.dump(out, open(os.path.join(HERE, 'output.json'), 'w'), indent=1)
print('\nALL CHECKS PASSED' if ok_all else '\nSOME CHECK FAILED')
sys.exit(0 if ok_all else 1)
