# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""Four-port polarimetric MUSIC for a two-column, dual-polarised panel. [rbm]

Port order: rx0 (+45, column 1), rx1 (-45, column 1), rx2 (+45, column 2), rx3 (-45, column 2).
Phase convention: z_ij = sum h_i conj(h_j) with i in column 1 and j in column 2,
dphi_c = wrap(arg(z_ij) + tare) = S * K * sin(theta), with K = 360 d / lambda in degrees of phase.
theta is the cone angle from the panel boresight, positive towards larger bearings.

Two estimators are given. `music_angles` is the closed form used in the paper (for two columns and one
path, MUSIC equals ESPRIT). `music_grid` is the textbook grid search over the MUSIC pseudo-spectrum and
is only here as an independent check of the closed form.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'config.json')))
K_DEG = float(CFG['K_deg'])                      # degrees of phase per unit of sin(theta)
SIGN = int(CFG['sign'])
TARE = {'02': float(CFG['tare02_deg']), '13': float(CFG['tare13_deg'])}
ALIAS_DEG = math.degrees(math.asin(180.0 / K_DEG))   # unambiguous half-window


def wrap(x):
    """Wrap a phase in degrees to [-180, 180)."""
    return (np.asarray(x, float) + 180.0) % 360.0 - 180.0


def theta_from_phase(dphi_c):
    """Cone angle (deg) from a calibrated phase difference (deg)."""
    return np.degrees(np.arcsin(np.clip(SIGN * wrap(dphi_c) / K_DEG, -1, 1)))


def whiten(R, noise):
    """Scale the covariance R [..., 4, 4] with the noise power of each port, noise [4]."""
    s = 1.0 / np.sqrt(np.maximum(np.asarray(noise, float), 1e-30))
    return R * np.outer(s, s)


def _tared(Q, tare):
    t = np.array([1, 1, np.exp(-1j * math.radians(tare['02'])), np.exp(-1j * math.radians(tare['13']))])
    return np.asarray(Q) * np.outer(t, np.conj(t))[None]


def music_angles(Q, tare=TARE):
    """Closed form. Q [n, 4, 4] whitened covariances -> angle (deg) of each one.

    The signal subspace is the main eigenvector e. The phase between its column-1 half and its
    column-2 half is the calibrated phase difference."""
    _, V = np.linalg.eigh(_tared(Q, tare))
    e = V[..., -1]
    phi = np.einsum('ni,ni->n', np.conj(e[:, 0:2]), e[:, 2:4])
    return theta_from_phase(-np.degrees(np.angle(phi)))


def music_grid(Q, tare=TARE, step_deg=0.001):
    """Grid search over the polarimetric MUSIC pseudo-spectrum, inside the unambiguous window.

    The steering matrix of direction theta is A = [I2; exp(-j S K sin(theta)) I2], one column per
    polarisation. With one source, the noise subspace En has rank 3 and the null spectrum is the
    smallest eigenvalue of A^H En En^H A. Its minimum gives the angle."""
    th = np.arange(-ALIAS_DEG + step_deg, ALIAS_DEG, step_deg)
    g = np.exp(-1j * np.radians(SIGN * K_DEG * np.sin(np.radians(th))))
    out = []
    for R in _tared(Q, tare):
        _, V = np.linalg.eigh(R)
        P = V[:, :3] @ np.conj(V[:, :3]).T                         # projector on the noise subspace
        A, B, D = P[0:2, 0:2], P[0:2, 2:4], P[2:4, 2:4]
        # M(theta) = A + g B + conj(g) B^H + D, a 2x2 Hermitian matrix for each theta
        M = A[None] + D[None] + g[:, None, None] * B[None] + np.conj(g)[:, None, None] * np.conj(B.T)[None]
        tr = np.real(M[:, 0, 0] + M[:, 1, 1]); det = np.real(M[:, 0, 0] * M[:, 1, 1] - M[:, 0, 1] * M[:, 1, 0])
        lam_min = tr / 2 - np.sqrt(np.maximum(tr ** 2 / 4 - det, 0))
        out.append(th[np.argmin(lam_min)])
    return np.array(out)
