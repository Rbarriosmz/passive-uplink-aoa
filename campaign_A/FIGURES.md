<!-- Autor: Ricardo Barrios [rbm] - iTEAM UPV -->
# Which data each figure uses

Every figure and table of Campaign A comes from one file, `data/srs_aoa_labelled.parquet`, with one row per SRS. This page gives, for each one, the rows it selects, how it groups them and what it computes. The column names are those of `data/README.md`.

## Common definitions

- **Bearing.** `theta_eje_deg` is the bearing of one SRS, with broadside at 90°. It is the closed-form arcsine of the calibrated phase `dphi_deg − 14.5°`.
- **Set-point.** One static position of one phone. Indoors a set-point is one value of `meas_id`. Outdoors it is one pair (`exp`, `ue`).
- **Set-point error.** The median of `theta_eje_deg` over the SRSs of the set-point, minus `gt_angle_deg`.
- **Window.** For precision, the rows of one set-point are sorted by `ts` and cut into non-overlapping windows of L = 24 SRSs. Each window gives one MUSIC bearing from the columns `h0_re`, `h0_im`, `h1_re` and `h1_im` (`scripts/campaign_a.py`, `music_from_h`).
- **Outdoor runs.** Exp1 has three phones, Exp3 has UE3 alone, and Exp4, Exp5, Exp6, Exp7 and Exp9 have four phones, with UE4 at 2, 4, 27, 42 and 61 m. Exp8 is marked `valido = False`.

## Fig. 3, indoor error against the true angle

| | |
|---|---|
| Script | `scripts/fig3_indoor_error.py` |
| Rows | `environment = indoor`, `band = n40` |
| Grouping | one set-point per `meas_id`, 16 set-points (UE1 6, UE2 8, UE3 2) |
| Plotted | set-point error against `gt_angle_deg`, one colour per `ue` |
| Text of the paper | the mean absolute error and the maximum of the 16 errors |

## Fig. 4, outdoor error against the true angle

| | |
|---|---|
| Script | `scripts/fig4_outdoor_error.py` |
| Rows | `environment = outdoor`, `band = n40` |
| Grouping | one set-point per (`exp`, `ue`), 54 set-points. They include Exp8 and UE4 of Exp10, who was walking |
| Plotted | set-point error against `gt_angle_deg`, colour per `ue`, marker per `site` (`parallel` or `face`) |
| Note | four UE4 points fall outside the y range of −16° to 20° and are not visible (Exp7 −21.3°, Exp8 −19.5°, Exp10 −28.1°, Exp12d +45.8°) |

## Table IV, indoor error per configuration

| | |
|---|---|
| Script | `scripts/tables_iv_v.py` |
| Rows | the 16 indoor set-points of Fig. 3 |
| Grouping | Exp1 UE1 (single-UE sweep), Exp2 all phones (multi-UE), Exp3 UE2 (alone), Exp4 UE2 (distance) |
| Computed | N, RMS, mean and largest absolute value of the set-point errors |
| Note | the printed table holds the live readings of the acquisition GUI (`data/labels/campaign_ledger.csv`), not the dataset. The script prints both |

## Table V, outdoor error per configuration

| | |
|---|---|
| Script | `scripts/tables_iv_v.py` |
| Rows | the outdoor set-points of UE1, UE2 and UE3 (UE4 is left out) |
| Grouping | by `site` and `ue`. The parallel rows include Exp8, which gives N = 10, 8 and 11 |
| Computed | mean error, Student-t 95% CI over the set-points with N − 1 degrees of freedom, and the standard deviation of the set-point errors |

## Fig. 5, multi-UE statistics

| | |
|---|---|
| Script | `scripts/fig5_multiue.py` |
| Rows | `environment = outdoor`, `exp` in Exp1, Exp3, Exp4, Exp5, Exp6, Exp7 and Exp9 |
| (a) | standard deviation (ddof = 1) of the window bearings of UE3 in each run |
| (b) | the same standard deviation for the 24 (run, UE) pairs, against the median `srs_sinr_db` of each pair. Spearman ρ and Pearson r of log10(std) |
| (c) | λ1/λ2 of the raw 2×2 covariance of each window. UE1, UE2 and UE3 are pooled over the five four-phone runs, at 2 m. UE4 has one box per run. Boxes are the quartiles, whiskers reach 1.5 times the interquartile range, and outliers are not drawn |

## Fig. 6, precision against SS-SINR

| | |
|---|---|
| Script | `scripts/fig6_precision_vs_sinr.py` |
| Rows | `environment = outdoor`, every (`site`, `exp`, `ue`) group except Exp8, both geometries |
| Windows | MUSIC bearing on a 0.05° grid. The window SINR is the linear-power mean of `srs_sinr_db` |
| Bins | 2 dB wide. In each bin, every group with at least 8 windows is centred on its own mean, and the pooled standard deviation is plotted. UE1 to UE3 and UE4 are binned apart |
| Curves | the noise-limited baseline of Eq. (5) with L = 24, at broadside and at 60° or 120° |
| Accuracy floor | windows with SINR of at least 10 dB, groups with at least 8 of them, median of the absolute mean error of UE1 to UE3 at 90° |

## Fig. 7, range tests

| | |
|---|---|
| Script | `scripts/fig7_range.py` |
| Indoor rows | `environment = indoor`, `exp = Exp4`, UE2 at 70°, one set-point per `meas_id`, distance from `gt_distance_m` (2, 4 and 6 m) |
| Outdoor rows | `environment = outdoor`, `ue = UE4`, Exp4, Exp5, Exp6, Exp7 and Exp9 at 2, 4, 27, 42 and 61 m |
| (a) | median `srs_sinr_db` of the set-point |
| (b) | absolute set-point error |
| (c) | mean `ue_ul_kbps` of the set-point, divided by 1000 |
| Note | the indoor 6 m point is the one that the correction changes, see DATA_CORRECTIONS.md |

## Figures that do not come from the dataset

Fig. 1 (block diagram) and Fig. 2 (photographs of the set-ups) are not data figures.
