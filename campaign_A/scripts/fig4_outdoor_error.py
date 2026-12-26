# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Fig. 4. Campaign A outdoors: AoA error of the 54 set-points in the parallel and face-to-face geometries. [rbm]

Data: environment = outdoor, band = n40, one set-point per (exp, ue), error = median(theta_eje_deg) - gt_angle_deg.
The 54 include Exp8 (valido = False) and the walking UE4 of Exp10, as in the published figure.
"""
import numpy as np

import campaign_a as A

print(f"Fig. 4 ({A.MODE})")
plt = A.mpl()
R = A.setpoints('outdoor', 'n40', by=('exp', 'ue'))
E = A.expected('fig4')
A.check('number of set-points', len(R), E['n_setpoints'], 0)
for k, n in E['n'].items():
    ue, site = k.split('/')
    A.check(f'set-points of {k}', sum(r['ue'] == ue and r['site'] == site for r in R), n, 0)
YL = (-16, 20)
off = [r for r in R if not YL[0] <= r['err'] <= YL[1]]
for r in off:
    A.note(f"{r['exp']}/{r['ue']} error {r['err']:+.1f} deg lies outside the y range of the figure")

fig, ax = plt.subplots(figsize=(4.3, 3.3))
ax.axhspan(-10, 10, color='#2da44e', alpha=0.07, lw=0)
ax.axhline(0, color='grey', ls=':', lw=1)
rng = np.random.default_rng(0)
for ue in ('UE1', 'UE2', 'UE3', 'UE4'):
    for site, mk, lab in (('parallel', 'o', 'parallel'), ('face', 's', 'face-to-face')):
        rs = [r for r in R if r['ue'] == ue and r['site'] == site]
        if rs:
            ax.scatter([r['gt'] + rng.uniform(-1.6, 1.6) for r in rs], [r['err'] for r in rs], s=36, marker=mk,
                       c=A.UE_COLOR[ue], edgecolor='k', lw=0.4, alpha=0.85, zorder=3, label=f"{ue} · {lab} ({len(rs)})")
ticks = sorted({r['gt'] for r in R})
ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}" for t in ticks], fontsize=7, rotation=90)
ax.set_ylim(*YL)
ax.set_xlabel('True AoA, array-axis convention (deg)'); ax.set_ylabel('AoA error (deg)')
ax.legend(fontsize=6, loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=2)
A.save(fig, 'fig4_outdoor_error')
ok = A.finish()
