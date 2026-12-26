# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Fig. 7. Campaign A: indoor (UE2 at 70 deg, 2 to 6 m) and outdoor (UE4, 2 to 61 m) range tests. [rbm]

Data, one set-point per point:
  indoor  environment = indoor, band = n40, exp = Exp4 (UE2), one set-point per meas_id, distance gt_distance_m
  outdoor environment = outdoor, band = n40, ue = UE4, exp = Exp4, Exp5, Exp6, Exp7 and Exp9 at 2, 4, 27, 42, 61 m
(a) median srs_sinr_db, (b) |median(theta_eje_deg) - gt_angle_deg|, (c) mean ue_ul_kbps / 1000.
"""
import matplotlib.ticker as mt
import numpy as np

import campaign_a as A

print(f"Fig. 7 ({A.MODE})")
plt = A.mpl()
IN = sorted([r for r in A.setpoints('indoor', 'n40') if r['exp'] == 'Exp4'], key=lambda r: r['dist'])
DIST = {'Exp4': 2, 'Exp5': 4, 'Exp6': 27, 'Exp7': 42, 'Exp9': 61}
OUT = sorted([r for r in A.setpoints('outdoor', 'n40', by=('exp', 'ue')) if r['ue'] == 'UE4' and r['exp'] in DIST], key=lambda r: DIST[r['exp']])
for r in OUT:
    r['dist'] = DIST[r['exp']]
E = A.expected('fig7')
for name, rows in (('indoor', IN), ('outdoor', OUT)):
    for k, r in enumerate(rows):
        e = E[name]
        A.check(f'{name} {r["dist"]:g} m, (a) median SS-SINR (dB)', r['sinr'], e['sinr'][k], 0.05)
        A.check(f'{name} {r["dist"]:g} m, (b) |AoA error| (deg)', abs(r['err']), e['abs_err'][k], 0.05)
        A.check(f'{name} {r["dist"]:g} m, (c) uplink (Mbit/s)', r['ul_mbps'], e['ul'][k], 0.05)
        print(f"   {name:7s} {r['dist']:4.0f} m  true {r['gt']:5.1f}  est {r['est']:6.2f}  error {r['err']:+6.2f}  SINR {r['sinr']:5.1f}  UL {r['ul_mbps']:5.2f}")

fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.3))
ST = ((IN, 'indoor n40 (UE2)', '#8250df', 'o-'), (OUT, 'outdoor n40 (UE4)', '#1f6feb', 's--'))
for a, key, lab, title in ((ax[0], 'sinr', 'median SS-SINR (dB)', '(a) link quality'),
                           (ax[1], 'abserr', '|AoA error| (deg)', '(b) AoA error'),
                           (ax[2], 'ul_mbps', 'uplink (Mbit/s)', '(c) throughput')):
    for rows, name, col, st in ST:
        y = [abs(r['err']) for r in rows] if key == 'abserr' else [r[key] for r in rows]
        a.plot([r['dist'] for r in rows], y, st, color=col, lw=1.4, ms=4.5, label=name)
    a.set_xscale('log'); a.set_xticks([2, 4, 6, 10, 27, 42, 61]); a.xaxis.set_major_formatter(mt.ScalarFormatter())
    a.xaxis.set_minor_formatter(mt.NullFormatter()); a.set_xlabel('range (m)'); a.set_ylabel(lab); a.set_title(title, fontsize=8.5)
ax[0].axhline(5, color='#d1242f', ls=':', lw=1, label='5 dB gate')
h, l = ax[0].get_legend_handles_labels()
ax[2].legend(h, l, fontsize=6.5, loc='center right')
fig.tight_layout()
A.save(fig, 'fig7_range')
ok = A.finish()
