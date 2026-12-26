# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Shared code for the Campaign A figures and tables: data loading, the estimator, statistics and checks. [rbm]

The estimator is the two-element MUSIC of the paper (for M = 2 it is the closed-form arcsine of the calibrated phase).
It is a port of the authors' aoa_v14.music_desde_h with quitar_dc=False and gating=False.

Two modes, chosen with the environment variable AOA_MODE or the flag --corrected of each script:
  published  the dataset exactly as released, which reproduces the figures of the paper (default)
  corrected  the same dataset with data/corrections.csv applied (see DATA_CORRECTIONS.md)
"""
import csv
import json
import os
import sys

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET = os.path.join(ROOT, 'data', 'srs_aoa_labelled.parquet')
CORRECTIONS = os.path.join(ROOT, 'data', 'corrections.csv')
EXPECTED = os.path.join(ROOT, 'scripts', 'expected.json')

MODE = 'corrected' if ('--corrected' in sys.argv or os.environ.get('AOA_MODE') == 'corrected') else 'published'
FIG_DIR = os.path.join(ROOT, 'figures', MODE)
os.makedirs(FIG_DIR, exist_ok=True)

# ------------------------------------------------------------------ constants of the array
C = 299792458.0
PHI_HW = 14.5                     # deg, hardware phase tare, applied as h1 <- h1 exp(-j phi_hw)
GEO = {'n40': (2345e6, 0.0639),   # carrier (Hz) and element spacing (m), d = lambda/2 at n40
       'n78': (3600e6, 0.0416)}
N_SCAN = 361                      # 0.5 deg MUSIC grid over [-90, +90]
REFINE = 15.0                     # half-width of the fine search (deg)
L_WIN = 24                        # SRSs per window for the precision figures
UE_COLOR = {'UE1': '#1f6feb', 'UE2': '#d1242f', 'UE3': '#2da44e', 'UE4': '#8250df'}


def geom(band):
    f, d = GEO[band]
    return C / f, d


# ------------------------------------------------------------------ data
def _corrections():
    if MODE != 'corrected':
        return []
    with open(CORRECTIONS, newline='') as f:
        return list(csv.DictReader(f))


def load(columns=None, environment=None, band=None, filters=None):
    """Read the labelled dataset into a dict of numpy arrays, with the corrections applied in corrected mode."""
    expr = None
    for col, val in (('environment', environment), ('band', band)):
        if val is not None:
            e = pc.field(col) == val
            expr = e if expr is None else expr & e
    if filters is not None:
        expr = filters if expr is None else expr & filters
    corr = _corrections()
    cols = None if columns is None else list(dict.fromkeys(list(columns) + (['meas_id', 'environment'] if corr else [])))
    t = pq.read_table(DATASET, columns=cols, filters=expr)
    out = {}
    for name in t.column_names:
        try:
            out[name] = t[name].to_numpy(zero_copy_only=False)
        except Exception:
            out[name] = np.array(t[name].to_pylist(), dtype=object)
    for c in corr:
        if c['column'] in out:
            m = (out['meas_id'] == c['meas_id']) & (out['environment'] == c['environment'])
            out[c['column']] = out[c['column']].astype(float).copy()
            out[c['column']][m] = float(c['corrected_value'])
    return out


def group_indices(d, *keys):
    """Map each tuple of key values to the integer indices of its rows."""
    out = {}
    cols = [d[k] for k in keys]
    for i in range(len(cols[0])):
        out.setdefault(tuple(c[i] for c in cols), []).append(i)
    return {k: np.array(v) for k, v in out.items()}


def h_complex(d, idx=None):
    s = slice(None) if idx is None else idx
    return d['h0_re'][s] + 1j * d['h0_im'][s], d['h1_re'][s] + 1j * d['h1_im'][s]


# ------------------------------------------------------------------ estimator
def theta_from_dphi(dphi_deg, band, phi_hw=PHI_HW):
    """Closed-form bearing (broadside = 90 deg) from the raw inter-antenna phase dphi = angle(conj(h0) h1)."""
    lam, d = geom(band)
    s = np.clip(lam * np.radians(np.asarray(dphi_deg, float) - phi_hw) / (2 * np.pi * d), -1.0, 1.0)
    return 90.0 - np.degrees(np.arcsin(s))


def music_from_h(h0, h1, band, phi_hw=PHI_HW, n_scan=N_SCAN, refine=REFINE):
    """Two-element MUSIC over a block of SRSs. Returns the bearing (deg, broadside = 90) or None."""
    lam, d = geom(band)
    c0 = np.asarray(h0, np.complex128)
    c1 = np.asarray(h1, np.complex128) * np.exp(-1j * np.radians(phi_hw))
    if c0.size < 2:
        return None
    dphi = float(np.degrees(np.angle(np.mean(np.conj(c1) * c0))))
    p0, p1 = float(np.mean(np.abs(c0) ** 2)), float(np.mean(np.abs(c1) ** 2))
    if p0 > 1e-20 and p1 > 1e-20:                                   # amplitude equalisation of aoa_v14
        c1 = c1 * np.clip(np.sqrt(p0 / p1), 0.5, 2.0)
    X = np.vstack([c0, c1])
    _, V = np.linalg.eigh(X @ X.conj().T / X.shape[1])
    En = V[:, :1]
    ang = np.linspace(-90, 90, n_scan)
    A = np.vstack([np.ones(n_scan, complex), np.exp(1j * 2 * np.pi * d * np.sin(np.radians(ang)) / lam)])
    spec = 1.0 / (np.abs((En.conj().T @ A)[0]) ** 2 + 1e-10)
    coarse = float(np.degrees(np.arcsin(np.clip(-lam * np.radians(dphi) / (2 * np.pi * d), -1, 1))))
    m = np.abs(ang - coarse) <= refine
    th = float(ang[m][np.argmax(spec[m])]) if m.any() else float(ang[np.argmax(spec)])
    return 90.0 - th


def eig_ratio(h0, h1, L=L_WIN):
    """lambda1/lambda2 of the raw 2x2 covariance of each non-overlapping window of L SRSs."""
    out = []
    for k in range(0, len(h0) - L + 1, L):
        X = np.vstack([np.asarray(h0[k:k + L], complex), np.asarray(h1[k:k + L], complex)])
        ev = np.linalg.eigvalsh(X @ X.conj().T / L)
        out.append(ev[1] / (ev[0] + 1e-10))
    return np.array(out)


def windowed(h0, h1, band, L=L_WIN, n_scan=N_SCAN):
    """MUSIC bearing of each non-overlapping window of L SRSs."""
    th = [music_from_h(h0[k:k + L], h1[k:k + L], band, n_scan=n_scan) for k in range(0, len(h0) - L + 1, L)]
    return np.array([t for t in th if t is not None])


def baseline(sinr_db, theta_axis_deg, band='n40', L=L_WIN):
    """Noise-limited baseline of Eq. (5) of the paper: var(dphi) = (1/L)(1 + g)/g^2, mapped to the bearing."""
    lam, d = geom(band)
    g = 10 ** (np.asarray(sinr_db, float) / 10)
    jac = lam / (2 * np.pi * d * np.abs(np.sin(np.radians(theta_axis_deg))))
    return np.degrees(jac * np.sqrt((1 + g) / g ** 2 / L))


# ------------------------------------------------------------------ set-points
def setpoints(environment, band='n40', by=('meas_id',)):
    """One row per set-point: the median per-SRS bearing of its SRSs against its true bearing."""
    d = load(columns=['exp', 'ue', 'site', 'meas_id', 'gt_angle_deg', 'gt_distance_m', 'theta_eje_deg',
                      'srs_sinr_db', 'ue_ul_kbps', 'valido'], environment=environment, band=band)
    rows = []
    for k, i in group_indices(d, *by).items():
        if any(x is None for x in k):
            continue
        gt = np.unique(d['gt_angle_deg'][i][np.isfinite(d['gt_angle_deg'][i].astype(float))])
        if len(gt) != 1:
            continue
        dist = np.unique(d['gt_distance_m'][i][np.isfinite(d['gt_distance_m'][i].astype(float))])
        ul = d['ue_ul_kbps'][i].astype(float); ul = ul[np.isfinite(ul)]
        est = float(np.median(d['theta_eje_deg'][i]))
        rows.append(dict(key='/'.join(map(str, k)), exp=str(d['exp'][i][0]), ue=str(d['ue'][i][0]), site=str(d['site'][i][0]),
                         gt=float(gt[0]), dist=float(dist[0]) if len(dist) == 1 else float('nan'), est=est,
                         err=est - float(gt[0]), sinr=float(np.median(d['srs_sinr_db'][i])),
                         ul_mbps=float(np.mean(ul)) / 1000 if len(ul) else float('nan'),
                         valido=bool(np.all(d['valido'][i])), n=int(len(i))))
    return rows


def t_ci(v, conf=0.95):
    v = np.asarray(v, float); n = len(v); m = float(np.mean(v))
    if n < 2:
        return m, float('nan'), float('nan'), float('nan'), n
    s = float(np.std(v, ddof=1)); h = stats.t.ppf(0.5 + conf / 2, n - 1) * s / np.sqrt(n)
    return m, m - h, m + h, s, n


# ------------------------------------------------------------------ checks against the paper
_EXP = json.load(open(EXPECTED))
RESULTS = []


def expected(fig):
    return _EXP[fig]


def check(label, got, paper, tol):
    """Compares a recomputed value with the value printed in the paper (only in published mode)."""
    if MODE != 'published':
        print(f"   {label:<52s} {got:9.3f}   (paper {paper:g})")
        return True
    ok = bool(np.isfinite(got) and abs(got - paper) <= tol)
    RESULTS.append(ok)
    print(f"   [{'PASS' if ok else 'FAIL'}] {label:<46s} paper {paper:9.3f}  got {got:9.3f}  (tol {tol:g})")
    return ok


def note(text):
    print(f"   [NOTE] {text}")


def save(fig, name):
    for ext in ('pdf', 'png'):
        fig.savefig(os.path.join(FIG_DIR, f"{name}.{ext}"), dpi=200, bbox_inches='tight', pad_inches=0.03)
    print(f"   wrote figures/{MODE}/{name}.pdf and .png")


def finish():
    if MODE == 'published':
        n, k = len(RESULTS), sum(RESULTS)
        print(f"   checks passed: {k}/{n}")
        return k == n
    return True


def mpl():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': 0.3, 'axes.axisbelow': True,
                         'figure.facecolor': 'white', 'pdf.fonttype': 42})
    return plt
