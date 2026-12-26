<!-- Autor: Ricardo Barrios [rbm] - iTEAM UPV -->
# Campaign A: uplink AoA of COTS 5G phones from native SRS with a two-element USRP B210

This repository holds the Campaign A data of the paper *Passive Uplink AoA of COTS 5G Handsets from Native SRS: From SDR Prototype to O-RAN Radio Unit*, together with one script per figure and table. Anyone can rebuild Figs. 3 to 7 and Tables IV and V of the paper from the data, and each script compares its own numbers with the printed ones.

## What Campaign A is

A single USRP B210 runs an unmodified srsRAN Project gNB on band n40 (2345 MHz, 20 MHz, TDD) with two coherent receive chains and two vertical omnidirectional antennas half a wavelength apart (6.39 cm). For every SRS of every phone, the gNB logs the complex channel of each antenna. The angle of arrival comes from the phase between the two antennas, after one fixed hardware tare of +14.5°. Up to four commercial phones (Samsung S23 and S25 Ultra) transmitted at the same time, each on its own SRS comb offset. A 3D-printed goniometer set the true angle within about ±1° to ±2°.

There are two environments.

- **Indoors** (11 July 2026), a laboratory and a common room, 16 set-points on n40.
- **Outdoors** (15 July 2026), in front of a glass façade, 54 set-points in two geometries. In the *parallel* geometry the phones stood 2 m from the array. In the *face-to-face* geometry they stood 11.5 m away, facing the façade. A fourth phone (UE4) was moved from 2 to 61 m.

## Quick start

You need Python 3.9 or later.

```bash
pip install -r requirements.txt
```

```bash
python scripts/reproduce_all.py
```

The run takes a few minutes, mostly for Fig. 6. It writes the figures to `figures/published/` and prints one `[PASS]` or `[FAIL]` line per number it compares with the paper. A `[FAIL]` is a result, not a crash. Each one is explained in [DATA_CORRECTIONS.md](DATA_CORRECTIONS.md).

To build the same figures with the two corrections of the ground truth applied, add `--corrected`. The figures then go to `figures/corrected/`.

```bash
python scripts/reproduce_all.py --corrected
```

Every script can also run on its own, for example `python scripts/fig7_range.py`.

## Contents

| Path | Content |
|---|---|
| `data/srs_aoa_labelled.parquet` | 545 123 SRSs with ground truth, band n40, both environments, 46 columns (28 MB). It holds the n40 rows of `labelled/srs_aoa_all.parquet` of the authors' release, unchanged, SHA-256 `2a5cdc8f…5d74` |
| `data/raw/` | The raw n40 SRSs, 4 210 730 rows in three files (213 MB), with the same 46 columns. The 545 123 rows with `labeled = True` carry the ground truth and are identical to the labelled file. The other rows were logged between set-points and have no ground truth |
| `data/corrections.csv` | Two corrections of the true angle, applied only with `--corrected` |
| `data/labels/` | The 95 JSON files written live by the acquisition GUI, which are the primary ground truth, and the field ledgers |
| `data/README.md` | The column schema, the conventions and how to compute the bearing yourself |
| `scripts/campaign_a.py` | Shared code: data loading, the two-element MUSIC estimator, statistics and checks |
| `scripts/fig3_…py` to `fig7_…py`, `tables_iv_v.py` | One script per figure or table |
| `scripts/expected.json` | The values printed in the paper, or read from the vector coordinates of its figures |
| `xlsx/` | The same data as Excel workbooks for inspection (in the Zenodo record only): the labelled SRSs split in three files (indoor, outdoor parallel, outdoor face-to-face) and `campaign_a_labels.xlsx` with the set-points, the data of Fig. 7, the GUI records and every label file. The rows of the indoor distance test are coloured: 2 m yellow, 4 m orange, 6 m green. Rebuilt with `python tools/export_xlsx.py` (needs `xlsxwriter`) |
| `FIGURES.md` | Which data, filters and recipe each figure uses |
| `DATA_CORRECTIONS.md` | The data correction, the differences between the paper and the data, and what the paper should change |

## Results of the check

In published mode, 93 of the 95 comparisons pass. The two that do not are small differences in the paper text, and Table IV is reported apart because it was not built from this dataset.

| Script | Checks |
|---|---|
| Fig. 3 | 5 of 6 (mean absolute error 3.8° against 3.7° printed) |
| Fig. 4 | 9 of 9 |
| Table V | 29 of 30 (one confidence limit −2.9° against −3.0° printed) |
| Fig. 5 | 18 of 18 |
| Fig. 6 | 8 of 8 |
| Fig. 7 | 24 of 24 |
| Table IV | compared with the live GUI readings, see DATA_CORRECTIONS.md |

## What is not here

- **The gNB logs** (3 GB compressed) are too large for GitHub. They will be deposited in a data repository with a DOI. The packet captures are never shared.
- **The n78 captures.** They ran on the n40 phase tare, so they are qualitative only, and the paper does not use them. They are left out of this repository.
- **Excel copies of the raw data.** At 4.2 million rows they would exceed both the Excel row limit and the GitHub file limit. Use the parquet files.
- **Campaign B** (Benetel RAN650, n77) is in a separate repository.

## Licence and citation

Code: MIT (see `LICENSE` at the top of the repository). Data: CC BY 4.0. The raw SRS files (`data/raw/`, 213 MB) are on Zenodo: https://doi.org/10.5281/zenodo.25658727. Please cite the paper and the dataset (see `CITATION.cff` at the top of the repository).
