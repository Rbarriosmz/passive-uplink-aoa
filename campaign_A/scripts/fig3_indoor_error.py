# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Fig. 3. Campaign A indoors: AoA error of the 16 n40 set-points against the true angle. [rbm]

Data: environment = indoor, band = n40, one set-point per meas_id, error = median(theta_eje_deg) - gt_angle_deg.
"""
import numpy as np

import campaign_a as A

print(f"Fig. 3 ({A.MODE})")
plt = A.mpl()
R = A.setpoints('indoor', 'n40')
E = A.expected('fig3')
A.check('number of set-points', len(R), E['n_setpoints'], 0)
for ue, n in E['n_ue'].items():
    A.check(f'set-points of {ue}', sum(r['ue'] == ue for r in R), n, 0)
err = np.array([r['err'] for r in R])
A.check('mean |error| (deg)', float(np.mean(np.abs(err))), E['mean_abs_err_deg'], 0.05)
A.check('max |error| (deg)', float(np.max(np.abs(err))), E['max_abs_err_deg'], 0.15)

fig, ax = plt.subplots(figsize=(4.3, 2.8))
ax.axhspan(-10, 10, color='#2da44e', alpha=0.07, lw=0)
ax.axhline(0, color='grey', ls=':', lw=1)
for ue in ('UE1', 'UE2', 'UE3'):
    rs = [r for r in R if r['ue'] == ue]
    ax.scatter([r['gt'] for r in rs], [r['err'] for r in rs], s=40, c=A.UE_COLOR[ue], edgecolor='k', lw=0.4, zorder=3,
               label=f"{ue} ({len(rs)} set-points)")
ticks = sorted({r['gt'] for r in R})
ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}" for t in ticks])
ax.set_ylim(-16, 20)
ax.set_xlabel('True AoA, array-axis convention (deg)'); ax.set_ylabel('AoA error (deg)')
ax.legend(fontsize=6.5, loc='upper right', ncol=3, handletextpad=0.2, columnspacing=0.6)
A.save(fig, 'fig3_indoor_error')
for r in sorted(R, key=lambda r: (r['ue'], r['gt'])):
    print(f"   {r['key']:<24s} {r['ue']} true {r['gt']:6.1f}  est {r['est']:6.2f}  error {r['err']:+6.2f}")
ok = A.finish()
