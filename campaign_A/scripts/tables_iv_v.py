# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Tables IV and V. AoA error per configuration, indoors and outdoors (n40). [rbm]

Set-point error = median(theta_eje_deg) - gt_angle_deg.
Table IV groups the indoor set-points by experiment: Exp1 single-UE sweep (UE1), Exp2 multi-UE, Exp3 UE2 alone,
Exp4 UE2 distance. Table V groups the outdoor set-points of UE1 to UE3 by geometry, including Exp8, with a
Student-t 95% CI over the set-points.
"""
import numpy as np

import campaign_a as A

print(f"Tables IV and V ({A.MODE})")
# ------------------------------------------------------------------ Table IV
R = A.setpoints('indoor', 'n40')
CFG = {'Single-UE sweep': ('Exp1', 'UE1'), 'Multi-UE (3 then 1)': ('Exp2', None), 'Alone': ('Exp3', 'UE2'),
       'Distance, 2 to 6 m': ('Exp4', 'UE2')}
P = A.expected('table4_published')
print('   Table IV from the dataset (median per-SRS bearing of each set-point)')
print(f"   {'configuration':<22s} {'N':>2s} {'RMS':>6s} {'bias':>7s} {'|e|max':>7s}   published N, RMS, bias, |e|max")
for name, (exp, ue) in CFG.items():
    e = np.array([r['err'] for r in R if r['exp'] == exp and (ue is None or r['ue'] == ue)])
    rms = float(np.sqrt(np.mean(e ** 2))); p = P[name]
    print(f"   {name:<22s} {len(e):2d} {rms:6.2f} {e.mean():+7.2f} {np.abs(e).max():7.2f}   "
          f"{p['N']}, {p.get('rms', '-')}, {p['bias']:+}, {p['max']}")
A.note('Table IV of the paper was filled with the live readings of the acquisition GUI, not with the dataset.')
print('   Live GUI reading (data/labels/campaign_ledger.csv) against the dataset, per indoor n40 set-point')
import csv, os
G = {}
for row in csv.DictReader(open(os.path.join(A.ROOT, 'data', 'labels', 'campaign_ledger.csv'))):
    if row['band'] == 'n40' and row['used'] == 'True':
        G[(f"exp{row['exp']}", row['ue'], row['fecha_local'][-8:])] = float(row['measured'])
for r in sorted(R, key=lambda r: r['key']):
    exp, ue, t = r['key'].split('_')
    gui = G.get((exp, ue, t))
    if gui is not None:
        flag = '   <- differs by more than 2 deg' if abs(gui - r['est']) > 2 else ''
        print(f"   {r['key']:<24s} GUI {gui:6.1f}  dataset {r['est']:6.2f}  difference {r['est'] - gui:+5.2f}{flag}")

# ------------------------------------------------------------------ Table V
print('\n   Table V from the dataset')
R = A.setpoints('outdoor', 'n40', by=('exp', 'ue'))
for key, (m_p, lo_p, hi_p, s_p, n_p) in A.expected('table5').items():
    site, ue = key.split('/')
    e = [r['err'] for r in R if r['site'] == site and r['ue'] == ue]
    m, lo, hi, s, n = A.t_ci(e)
    print(f"   {key:<14s} mean {m:+6.2f}  CI [{lo:+6.2f}, {hi:+6.2f}]  sigma {s:5.2f}  N {n}")
    A.check(f'{key} mean error', m, m_p, 0.05); A.check(f'{key} CI low', lo, lo_p, 0.05)
    A.check(f'{key} CI high', hi, hi_p, 0.05); A.check(f'{key} sigma', s, s_p, 0.05); A.check(f'{key} N', n, n_p, 0)
ok = A.finish()
