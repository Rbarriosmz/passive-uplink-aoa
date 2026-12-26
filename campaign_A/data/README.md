<!-- Autor: Ricardo Barrios [rbm] - iTEAM UPV -->
# The dataset

`srs_aoa_labelled.parquet` holds 545 123 SRSs on band n40, one per row, each with its ground truth: 401 223 outdoor and 143 900 indoor (SHA-256 `2a5cdc8fb0ce947f574032e38830ff71f6d56bb476ef2b10aa0669f5e2795d74`). They are the n40 rows of `labelled/srs_aoa_all.parquet` of the authors' release, unchanged. The 48 788 indoor n78 rows of that file are left out, because the paper does not use them.

`raw/` holds every n40 SRS that the gNB logged, with the same 46 columns. Rows with `labeled = True` carry the ground truth and are identical to `srs_aoa_labelled.parquet`. Rows with `labeled = False` were logged between set-points, while phones were being moved, and their ground-truth columns are empty.

| File | Rows | Labelled | SHA-256 |
|---|---|---|---|
| `raw/srs_raw_indoor_n40.parquet` | 1 551 691 | 143 900 | `7a8a0a77937598ce4d27ffdcaaa124a9af034ce0a04a38a5780d89870ca936b0` |
| `raw/srs_raw_outdoor_n40_part1.parquet` | 1 329 519 | first half in time | `5a48ac257826f0820f378e640adb6a1c76ae18458d949b2a38952aa175d163b8` |
| `raw/srs_raw_outdoor_n40_part2.parquet` | 1 329 520 | second half in time | `74a781c9f7768486b1023cbed0a36537afd2e67c591a44ff616a9fe687cb94a6` |

The outdoor file is split in two halves by time so that each file stays under the 100 MB limit of GitHub. Read both and concatenate them. The format is Apache Parquet with zstd compression.

Read it with pyarrow or pandas:

```python
import pyarrow.parquet as pq
t = pq.read_table("data/srs_aoa_labelled.parquet", filters=[("environment", "=", "indoor"), ("band", "=", "n40")])
```

`labels/` holds the 95 JSON files that the acquisition GUI wrote during the captures, which are the primary ground truth, and the field ledgers. `corrections.csv` lists the two corrections of the true angle described in `../DATA_CORRECTIONS.md`.

The sections below are the schema of the authors' release.

## 2. Labels — how to slice the data

| Column | Values |
|---|---|
| `environment` | `indoor` (192,688) · `outdoor` (401,223) |
| `band` | `n40` (545,123) |
| `campaign` | `indoor_multiband` · `outdoor_n40_20260715` |
| `site` | `parallel`, `face` (outdoor) · `IMMLAB common room (setup 2)`, `Lab (setup 1)` (indoor) |
| `exp` | `Exp1`…`Exp5` (indoor) · `Exp1`…`Exp12d` (outdoor) — **unique only together with `campaign`** |
| `ue` | `UE1` (S23) · `UE2` (S25 Ultra "Handy") · `UE3` (S25 Ultra) · `UE4` (2nd S23, outdoor only, the moving one) |
| `labeled` | `True` = has ground truth (all of `srs_aoa_labelled.parquet`) · `False` = logged between set-points (`raw/` only) |
| `valido` | `False` ⇒ excluded measurement (e.g. outdoor Exp8) |

> Every row of this file has `labeled = True`. The rows logged between set-points (`labeled = False`) are only in the full release.

## 3. Schema (46 columns)

**Identity / time** — `ts` (gNB log, **UTC**), `ts_local` (local = UTC+2), `campaign`, `environment`,
`band`, `site`, `exp`, `ue`, `rnti`/`rnti_hex` (radio identity per attach), `slot`, `src_log`

**SRS resource** — `comb` (comb-4), `crb_start`, `crb_end`, `symb_start`, `symb_end`, `seq_id`

**gNB measurements (per occasion, as logged by srsRAN)**
- `t_align_ns` — timing alignment [ns] · `epre_db` — energy per RE [dB]
- `rsrp_db` — SRS RSRP [dB] · `noise_var_db` — noise/residual variance [dB]
- `srs_sinr_db` = `rsrp_db − noise_var_db` [dB] · `proc_t_us` — PHY processing time [µs]

**Channel matrix H (the AoA input)** — `H = h_scale · [h0; h1]`, one complex value per RX antenna
- `h_scale` (real scalar; does not affect inter-antenna phase)
- `h0_re`,`h0_im` (antenna 0 = RX2-A, reference) · `h1_re`,`h1_im` (antenna 1 = RX2-B)
- `dphi_deg` — raw inter-antenna phase `∠(conj(h0)·h1)` [deg], **uncalibrated**

**Bearing** — `theta_eje_deg` — AoA [deg], broadside = 90° (see §4)

**Ground truth** — `labeled`, `valido`, `gt_angle_deg`, `gt_distance_m`, `gt_height_m`,
`gt_elevation_deg` (indoor only), `meas_id` (indoor only)

**UE drive-test (joined by timestamp)** — `ue_rsrp_dbm`, `ue_sinr_db`, `ue_ul_kbps`, and
indoor-only `ue_rsrq_db`, `ue_rssi_dbm`, `ue_cqi`, `ue_ta`, `ue_dl_kbps`

## 4. Reproducing the bearing from `dphi_deg`

The array is a **two-element phase interferometer** (MUSIC on M=2 reduces to the closed-form
arcsine — no super-resolution). Convention: **broadside = 90°**.

```python
import numpy as np, pyarrow.parquet as pq
C, PHI = 299792458.0, 14.5                 # phi_hw: broadside hardware phase offset [deg]
GEO = {"n40": (2345e6, 0.0639),            # (carrier, element spacing) -> d = lambda/2 exactly
}
t = pq.read_table("data/srs_aoa_labelled.parquet", columns=["band", "dphi_deg", "theta_eje_deg"])
band, dphi = t["band"][0].as_py(), np.array(t["dphi_deg"])
f, d = GEO[band]; lam = C / f
sin_t = np.clip(lam * np.radians(dphi - PHI) / (2*np.pi*d), -1, 1)
theta = 90.0 - np.degrees(np.arcsin(sin_t))   # == theta_eje_deg
```

`phi_hw = +14.5°` was measured once (conducted splitter, then OTA broadside tare) and reused for
both campaigns; it is a **broadside** hardware offset only.

## 5. Provenance and caveats

- **Radio:** one USRP B210 (serial 30F7DC2), **2T2R**, single shared LO, two coherent RX on
  RX2-A/RX2-B, **d = 6.39 cm = λ/2** at n40 (d/λ = 0.4998). RX gain fixed at 28 dB.
- **Stack:** srsRAN Project 25.10 (SRS sounding native since 25.04 — **no source patch**), Open5GS 5GC.
  SRS comb-4, 1 symbol, 10 ms period (~100 occasions/s per UE). `phy_level: debug` prints H per occasion.
- **Ground truth:** bearings set with a **3D-printed circular goniometer**; reference uncertainty
  **≈ ±1–2°**. The larger measured errors (≈±6–10° off broadside) are **estimator error dominated by
  site multipath**, not reference error.
- **`noise_var_db` is not a thermal floor.** It falls ~7 dB as a handset recedes: it behaves as a
  channel-estimation residual on the SRS REs. Treat `srs_sinr_db` as a channel-estimate-quality
  metric rather than a calibrated SNR.
- **Time join:** gNB clock is UTC, drive-test is local; joined with a fixed **+2 h** offset.
- **Outdoor exclusions:** occasions before **2026-07-15 10:40 local** used a wrong array spacing and
  are **not** in this dataset. `Exp8` is flagged `valido=False`. See `labels/descartes.csv`.
- **Correction (2026-07-16):** two outdoor set-points logged as `50°` (Exp12a/Exp12b, UE2) were a
  GUI typo — UE2 stood at **60°** throughout. Corrected here and in `labels/`. Indoor `50°`
  set-points are genuine.
- **Timing observables.** `t_align_ns` (the gNB's SRS-derived timing alignment) is **complete** on every
  row and is the timing primitive used in the paper. The UE-side **timing advance is NOT available**:
  the drive-test app exposes a `TA` column but never populated it, so `ue_ta` is empty throughout
  (as are `ue_rssi_dbm` and `ue_cqi`). Fixed for future campaigns.

