# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Fig. 6. Campaign A outdoors: windowed AoA precision against the SS-SINR, with the noise-limited baseline. [rbm]

Data: environment = outdoor, band = n40, every (site, exp, ue) group except Exp8, rows sorted by ts.
Each non-overlapping window of L = 24 SRSs gives one MUSIC bearing (0.05 deg grid) and one SINR, the linear-power
mean of srs_sinr_db over the window. Windows go into 2 dB bins; inside a bin, each group with at least 8 windows is
centred on its own mean, and the pooled standard deviation is the precision. UE1 to UE3 and UE4 are binned apart.
Bias floor: windows with SINR >= 10 dB, groups with >= 8 such windows, median |mean - gt_angle_deg| of UE1 to UE3 at 90 deg.
"""
import numpy as np

import campaign_a as A

print(f"Fig. 6 ({A.MODE})")
plt = A.mpl()
d = A.load(columns=['site', 'exp', 'ue', 'ts', 'srs_sinr_db', 'gt_angle_deg', 'h0_re', 'h0_im', 'h1_re', 'h1_im'], environment='outdoor', band='n40')
W = {}
for (site, exp, ue), i in A.group_indices(d, 'site', 'exp', 'ue').items():
    if ue is None or exp == 'Exp8':
        continue
    i = i[np.argsort(d['ts'][i], kind='stable')]
    h0, h1 = A.h_complex(d, i); nw = len(i) // A.L_WIN
    s = d['srs_sinr_db'][i][:nw * A.L_WIN].reshape(nw, A.L_WIN)
    th = np.array([A.music_from_h(h0[k * A.L_WIN:(k + 1) * A.L_WIN], h1[k * A.L_WIN:(k + 1) * A.L_WIN], 'n40', n_scan=3601) for k in range(nw)])
    W[(site, exp, ue)] = dict(theta=th, sinr=10 * np.log10(np.mean(10 ** (s / 10), axis=1)), gt=float(d['gt_angle_deg'][i[0]]))
EDGES = range(-6, 16, 2)


def bins(is4):
    out = {}
    for lo in EDGES:
        pooled = []
        for k, v in W.items():
            if (k[2] == 'UE4') != is4:
                continue
            m = (v['sinr'] >= lo) & (v['sinr'] < lo + 2)
            if m.sum() >= 8:
                pooled.append(v['theta'][m] - v['theta'][m].mean())
        out[lo] = float(np.std(np.concatenate(pooled), ddof=1)) if pooled else np.nan
    return out


B123, B4 = bins(False), bins(True)
bias = []
for k, v in W.items():
    m = v['sinr'] >= 10
    if k[2] != 'UE4' and abs(v['gt'] - 90) < 1 and m.sum() >= 8:
        bias.append(abs(v['theta'][m].mean() - v['gt']))
floor = float(np.median(bias))
E = A.expected('fig6')
for lo, v in E['bins_ue123_deg'].items():
    A.check(f'UE1-UE3 precision, {lo} to {int(lo) + 2} dB (deg)', B123[int(lo)], v, max(0.02, 0.02 * v))
A.check('bias floor at broadside (deg)', floor, E['bias_floor_broadside_deg'], 0.05)
A.check('baseline at 5 dB, broadside (deg)', float(A.baseline(5, 90)), E['baseline_5db_broadside_deg'], 0.05)
A.check('baseline at 5 dB, 60/120 deg (deg)', float(A.baseline(5, 60)), E['baseline_5db_60_120_deg'], 0.05)

fig, ax = plt.subplots(figsize=(4.3, 3.0))
x = np.linspace(-6, 16, 300)
ax.plot(x, A.baseline(x, 90), 'k-', lw=1.6, label=f'baseline $L$ = {A.L_WIN}, broadside ($\\theta$ = 90°)')
ax.plot(x, A.baseline(x, 60), 'k--', lw=1.6, label=f'baseline $L$ = {A.L_WIN}, $\\theta$ = 60°/120°')
c = np.array([lo + 1 for lo in EDGES])
ax.plot(c, [B123[lo] for lo in EDGES], 'o-', color='#c8102e', ms=6, lw=1.5, label='measured, UE1 to UE3 (60°/90°/120°)')
ax.plot(c, [B4[lo] for lo in EDGES], 's', mfc='none', mec='#c8102e', ms=6, mew=1.1, label='measured, UE4 (low-SINR runs)')
ax.axhline(floor, color='#1f77b4', ls='-.', lw=0.9, label='accuracy floor (median |bias|, broadside)')
ax.axvline(5, color='grey', ls=':', lw=1); ax.text(5.2, 0.4, 'empirical gate 5 dB', rotation=90, fontsize=7, color='grey')
ax.set_yscale('log'); ax.set_xlim(-6, 16); ax.set_ylim(0.3, 40)
ax.set_xlabel('per-SRS SS-SINR (dB), 2-dB bins'); ax.set_ylabel(f'$\\sigma_\\theta$ per window of {A.L_WIN} SRSs (deg)')
ax.legend(fontsize=6, loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=2)
A.save(fig, 'fig6_precision_vs_sinr')
print('   bins UE1-UE3:', {lo: round(v, 3) for lo, v in B123.items()})
print('   bins UE4    :', {lo: round(v, 3) for lo, v in B4.items()})
ok = A.finish()
