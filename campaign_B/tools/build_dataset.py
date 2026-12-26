# -*- coding: utf-8 -*-
# Autor: Ricardo Barrios [rbm] - iTEAM UPV
"""How data/captures.npz and data/setpoints.csv were built from the authors' processed captures. [rbm]

This script is kept for traceability. It needs the full campaign tree (about 140 MB of per-SRS covariances),
which is not part of this package, so it does not run here.
  AOA/resultados/estaticos_29sep.csv   one row per static capture and UE, with the true cone angle
  AOA/datos/29sep/<key>.npz            R [n_srs, 4, 4] subcarrier covariance of each SRS, ruido [n_srs, 4], valida [n_srs]
  AOA/datos/29sep_cir/<key>.npz        Hm [4, 120] time-averaged channel of the capture
Selection: line of sight and |theta| < 14 deg (49 captures). The two tare captures are flagged, which leaves 47.
"""
import sys

import numpy as np
import pandas as pd

AOA = sys.argv[1]
E = pd.read_csv(f"{AOA}/resultados/estaticos_29sep.csv")
B = E[(E.vis == 'LOS') & (E.theta.abs() < 14.0)].reset_index(drop=True)
R, N, H, n = [], [], [], []
for r in B.itertuples():
    d = np.load(f"{AOA}/datos/29sep/{r.captura}__{r.ue}.npz"); ok = d['valida']
    R.append(d['R'][ok].sum(axis=0).astype(np.complex128))          # one covariance per capture, all valid SRS
    N.append(np.mean(d['ruido'][ok], axis=0).astype(np.float64))    # noise power of each port, mean of the capture
    n.append(int(ok.sum()))
    H.append(np.load(f"{AOA}/datos/29sep_cir/{r.captura}__{r.ue}.npz")['Hm'].astype(np.complex128))
key = np.array([f"{c}__{u}" for c, u in zip(B.captura, B.ue)])
np.savez_compressed('data/captures.npz', key=key, R=np.stack(R), noise=np.stack(N), Hm=np.stack(H))
pd.DataFrame(dict(key=key, capture=B.captura, ue_campaign=B.ue, ue_paper=B.ue.map({'S23': 'UE1', 'S25': 'UE2'}), point=B.punto,
                  visibility='LoS', tare_capture=B.calibrador.astype(bool), in_47_paper=~B.calibrador.astype(bool),
                  theta_true_deg=B.theta, n_srs_valid=n, theta_music_paper_deg=B.th_music_c)).to_csv('data/setpoints.csv', index=False)
