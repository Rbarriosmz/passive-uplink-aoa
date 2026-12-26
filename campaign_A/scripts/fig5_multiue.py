# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Fig. 5. Campaign A outdoors: multi-UE statistics. [rbm]

Data: environment = outdoor, band = n40, runs Exp1 (3 UEs), Exp3 (UE3 alone) and the five 4-UE runs
Exp4, Exp5, Exp6, Exp7 and Exp9 (Exp8 is excluded, valido = False). Rows of each (run, UE) are sorted by ts.
  (a) standard deviation (ddof = 1) of the MUSIC bearings of non-overlapping windows of L = 24 SRSs, UE3 only
  (b) the same standard deviation against the median srs_sinr_db of each (run, UE), 24 points
  (c) eigenvalue ratio lambda1/lambda2 of the raw 2x2 covariance of each window; UE1 to UE3 pooled over the five
      4-UE runs, UE4 one box per run; boxes are the quartiles and whiskers 1.5 IQR, no outliers drawn
"""
import numpy as np
import pyarrow.compute as pc
from scipy import stats

import campaign_a as A

print(f"Fig. 5 ({A.MODE})")
plt = A.mpl()
R4 = ['Exp4', 'Exp5', 'Exp6', 'Exp7', 'Exp9']
DIST = {'Exp4': 2, 'Exp5': 4, 'Exp6': 27, 'Exp7': 42, 'Exp9': 61}
RUNS = {'Exp1': ['UE1', 'UE2', 'UE3'], 'Exp3': ['UE3'], **{e: ['UE1', 'UE2', 'UE3', 'UE4'] for e in R4}}
d = A.load(columns=['exp', 'ue', 'ts', 'srs_sinr_db', 'h0_re', 'h0_im', 'h1_re', 'h1_im'], environment='outdoor', band='n40',
           filters=pc.field('exp').isin(list(RUNS)))
g = A.group_indices(d, 'exp', 'ue')
S = {}
for e, ues in RUNS.items():
    for u in ues:
        i = g[(e, u)]; i = i[np.argsort(d['ts'][i], kind='stable')]
        h0, h1 = A.h_complex(d, i)
        th = A.windowed(h0, h1, 'n40')
        S[(e, u)] = dict(std=float(np.std(th, ddof=1)), sinr=float(np.median(d['srs_sinr_db'][i])), lam=A.eig_ratio(h0, h1))
E = A.expected('fig5')
for e, v in E['a_ue3_std_deg'].items():
    A.check(f'(a) UE3 std in {e} (deg)', S[(e, 'UE3')]['std'], v, 0.005)
x = np.array([s['sinr'] for s in S.values()]); y = np.array([s['std'] for s in S.values()])
A.check('(b) number of (run, UE) points', len(S), E['b_n_points'], 0)
A.check('(b) Spearman rho', float(stats.spearmanr(x, y).statistic), E['b_spearman'], 0.005)
A.check('(b) Pearson r of log10(std)', float(stats.pearsonr(x, np.log10(y)).statistic), E['b_pearson_log'], 0.005)
boxes = [(f'{u} 2 m', np.concatenate([S[(e, u)]['lam'] for e in R4]), u) for u in ('UE1', 'UE2', 'UE3')] + \
        [(f'UE4 {DIST[e]} m', S[(e, 'UE4')]['lam'], 'UE4') for e in R4]
for name, v, _ in boxes:
    q = np.percentile(v, [25, 50, 75]); p = E['c_quartiles_from_figure'][name]
    A.check(f'(c) {name} median', float(q[1]), p[1], 0.01 * p[1])

fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.5))
a = ax[0]
lab = ['1 UE\nE3', '3 UE\nE1'] + [f'4 UE\nE{e[3:]}' for e in R4]
val = [S[('Exp3', 'UE3')]['std'], S[('Exp1', 'UE3')]['std']] + [S[(e, 'UE3')]['std'] for e in R4]
a.bar(range(len(val)), val, color='#E69F00', edgecolor='#7a5300', width=0.65)
for k, v in enumerate(val):
    a.text(k, v + 0.015, f'{v:.2f}', ha='center', fontsize=7)
a.set_xticks(range(len(val))); a.set_xticklabels(lab, fontsize=6.5); a.set_ylim(0, 1.0)
a.set_ylabel(f'windowed AoA std (deg), $L$ = {A.L_WIN}'); a.set_title('(a) UE3 @ 90° vs no. of UEs', fontsize=8)
a = ax[1]
for u, mk, col in (('UE1', 'o', '#2a78d6'), ('UE2', 's', '#1baf7a'), ('UE3', 'D', '#eda100'), ('UE4', '^', '#008300')):
    ks = [k for k in S if k[1] == u]
    a.scatter([S[k]['sinr'] for k in ks], [S[k]['std'] for k in ks], marker=mk, c=col, edgecolor='white', lw=0.4, s=26, label=u)
a.set_yscale('log'); a.set_xlabel('own median SS-SINR (dB)'); a.set_ylabel('windowed AoA std (deg)')
a.text(0.03, 0.05, f"Spearman $\\rho$ = {stats.spearmanr(x, y).statistic:.2f}", transform=a.transAxes, fontsize=7)
a.legend(fontsize=6.5, loc='upper right'); a.set_title('(b) precision vs own SS-SINR', fontsize=8)
a = ax[2]
COL = {'UE1': '#2a78d6', 'UE2': '#1baf7a', 'UE3': '#eda100', 'UE4': '#008300'}
bp = a.boxplot([b[1] for b in boxes], showfliers=False, patch_artist=True, widths=0.55,
               medianprops=dict(color='black', lw=1.2))
for patch, b in zip(bp['boxes'], boxes):
    patch.set_facecolor(COL[b[2]]); patch.set_alpha(0.8)
a.set_yscale('log'); a.set_xticks(range(1, len(boxes) + 1))
a.set_xticklabels([b[0].replace(' ', '\n', 1).replace(' m', 'm') for b in boxes], fontsize=6.5)
a.set_ylabel('$\\lambda_1/\\lambda_2$ (per window of 24 SRSs)'); a.set_title('(c) covariance eigenvalue ratio', fontsize=8)
fig.tight_layout()
A.save(fig, 'fig5_multiue')
ok = A.finish()
