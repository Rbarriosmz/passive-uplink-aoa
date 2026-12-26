<!-- Autor: Ricardo Barrios [rbm] - iTEAM UPV -->
# Four-port MUSIC for uplink AoA from native SRS

This package contains the angle-of-arrival estimator used in Campaign B of the paper, together with a compact data set and a script that reproduces the published numbers. It was prepared so that anyone can run it on another computer and obtain the same results as the authors.

## What the estimator does

The radio unit has four receive ports: two columns, and two polarisations (+45° and −45°) in each column. The phone transmits the SRS from one port, so the link is 1×4.

The estimator works in four steps.

1. It takes the 4×4 covariance of the four ports, built from the SRS subcarriers.
2. It whitens the covariance with the noise power of each port.
3. It removes the hardware phase of each polarisation pair (the tare), which is 56.82° for the +45° pair and 129.79° for the −45° pair.
4. It takes the main eigenvector and measures the phase between its column 1 half and its column 2 half. This phase gives the angle through θ = asin(Δφ / K), where K = 360° d/λ = 629°.

For two columns and one path, MUSIC has a closed form and gives the same angle as ESPRIT. The package uses the closed form (`music_angles`) and also includes the classic grid search over the MUSIC pseudo-spectrum (`music_grid`) to show that both agree.

MUSIC and ESPRIT are well-known algorithms. This code is the implementation that the paper applies to a commercial O-RAN radio unit, and it is shared for reproducibility.

## How to run it

You need Python 3.9 or later and NumPy. Nothing else is required.

```bash
pip install -r requirements.txt
```

```bash
python reproduce.py
```

The script takes a few seconds. It prints four checks and finishes with `ALL CHECKS PASSED`. Its exit code is 0 only when every check passes. It also writes `output.json` with the angle of each set-point.

## What you should see

| Check | Expected result |
|---|---|
| 1. Synthetic source at a known angle | error below 1e-6° |
| 2. Angle of the 49 captures against the authors' analysis | largest difference 0.00008° |
| 3. Closed form against grid-search MUSIC (step 0.001°) | largest difference 0.0005° |
| 4. RMS error on the 47 static line-of-sight set-points | 1.0547° (1.05° in the paper), bias +0.0767° |

Check 4 also reproduces the seven points of the figure that shows the error against the SRS sub-band width.

| Sub-band width | RMS error |
|---|---|
| 0.36 MHz (3 RE) | 3.5613° |
| 0.72 MHz (6 RE) | 3.3455° |
| 1.44 MHz (12 RE) | 3.2229° |
| 3.60 MHz (30 RE) | 1.9154° |
| 7.20 MHz (60 RE) | 1.1520° |
| 10.80 MHz (90 RE) | 1.1036° |
| 14.28 MHz (119 RE) | 1.0558° |

The expected values are stored in `expected.json`. They come from the authors' original analysis and not from this package, so the comparison is a real test.

## Files

| File | Content |
|---|---|
| `music4.py` | The estimator: `whiten`, `music_angles` (closed form), `music_grid` (grid search), `theta_from_phase` |
| `config.json` | Constants: carrier 3879.99 MHz, column spacing 13.5 cm, K, sign, and the two tares |
| `reproduce.py` | Runs the four checks |
| `expected.json` | Values of the paper that the script compares with |
| `data/setpoints.csv` | One row per capture: UE, point, true angle, and whether it belongs to the 47 set-points |
| `data/captures.npz` | `R` [49, 4, 4] covariance of each capture, `noise` [49, 4] noise power of each port, `Hm` [49, 4, 120] time-averaged channel, `key` [49] |
| `tools/build_dataset.py` | How the compact data were built from the full campaign (for traceability, it needs the raw data) |

## The data

The data come from the static captures of 29 September 2026 (band n77, 3879.99 MHz). There are 49 captures in line of sight and inside the ±14° service window. Two of them were used to measure the tares, so they are left out of the evaluation, which leaves the 47 set-points of the paper. In the paper, UE1 is the Galaxy S23 and UE2 is the Galaxy S25 Ultra.

The true angle of each set-point is the cone angle from the panel boresight, obtained from the surveyed positions. It is positive towards larger bearings.

The package starts from the covariance of each capture. The earlier steps of the chain are not included: the SRS channel estimation in the gNB, the compensation of the fixed delay of 810.2 ns between the two columns, and the sum over the valid SRS of the capture. The full Campaign B data (per-SRS channels of all 41 captures, about 14 GB) are on Zenodo: https://doi.org/10.5281/zenodo.25658727.

## Using the estimator with your own data

```python
import numpy as np
from music4 import whiten, music_angles

# H: channel estimates of one SRS, shape [4 ports, n subcarriers]
R = H @ np.conj(H).T                      # 4x4 covariance over the subcarriers
Q = whiten(R, noise_power_per_port)       # noise_power_per_port has shape [4]
theta = music_angles(Q[None])[0]          # cone angle in degrees
```

Three points need attention with another panel or another radio unit.

- The port order must be +45 and −45 of column 1, followed by +45 and −45 of column 2.
- The tares belong to this radio unit and this gain state. Another unit needs its own tares, which can be measured with a phone at a known angle. Pass them as `music_angles(Q, tare={'02': ..., '13': ...})`.
- The column spacing here is 1.747 wavelengths, so the angle is unambiguous only inside ±16.6°. Outside this window the estimate jumps to an alias.

## Licence and citation

The code is released under the MIT licence (see `LICENSE` at the top of the repository). The compact data in `data/` are released under CC BY 4.0, as is the full dataset on Zenodo.

If you use this code or data, please cite the paper and the dataset (see `CITATION.cff` at the top of the repository):

- R. N. Barrios-Muñoz, A. Akhtarshenas, D. Gomez-Barquero, and D. López-Pérez, "Passive Uplink AoA of COTS 5G Handsets from Native SRS: From SDR Prototype to O-RAN RU," submitted to *IEEE Transactions on Wireless Communications*, 2026.
- Dataset: https://doi.org/10.5281/zenodo.25658727
