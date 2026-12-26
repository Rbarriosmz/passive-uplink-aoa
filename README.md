# Passive uplink AoA of COTS 5G handsets from native SRS

Code that reproduces the results of:

> R. N. Barrios-Muñoz\*, A. Akhtarshenas\*, D. Gomez-Barquero, and D. López-Pérez, "Passive Uplink AoA of COTS 5G Handsets from Native SRS: From SDR Prototype to O-RAN RU," submitted to *IEEE Transactions on Wireless Communications*, 2026.
>
> \*Equal contribution.

The paper estimates the uplink angle of arrival (AoA) of unmodified commercial 5G phones from the per-port sounding reference signal (SRS) channel that an open-source gNB already computes. No positioning protocol or phone cooperation is used. It does so on two platforms:

| Folder | Campaign | Platform | What it reproduces |
|---|---|---|---|
| [`campaign_A/`](campaign_A/) | A | Two-element USRP B210 with srsRAN, band n40, indoor and outdoor | Figs. 3–7 and Tables IV–V |
| [`campaign_B/`](campaign_B/) | B | Commercial Benetel RAN650 O-RAN radio unit with OCUDU, band n77, carrier-phase GNSS ground truth | Four-port MUSIC accuracy (Table VI), the 47 static set-points and the sub-band curve of Fig. 12 |

**Data:** the full data of both campaigns are on Zenodo: [10.5281/zenodo.25658727](https://doi.org/10.5281/zenodo.25658727). This repository holds the code and the small data needed to run it.

## Quick start

You need Python 3.9 or later.

```bash
# Campaign B: four-port MUSIC on the O-RAN radio unit (a few seconds)
cd campaign_B
pip install -r requirements.txt
python reproduce.py          # ends with "ALL CHECKS PASSED"

# Campaign A: two-element USRP B210 prototype (a few minutes)
cd ../campaign_A
pip install -r requirements.txt
python scripts/reproduce_all.py
```

Each folder has its own README with the details: data format, conventions, and what each check compares.

## Related work

- R. N. Barrios-Muñoz, A. Akhtarshenas, D. Gomez-Barquero, and D. López-Pérez, "Passive AoA Estimation of COTS 5G NR Handsets from Uplink SRS: A Practical USRP-B210 Implementation," arXiv:2608.00080, 2026. https://arxiv.org/abs/2608.00080

## Licence

Code: MIT (see `LICENSE`). Data: CC BY 4.0. Please cite the paper and the dataset (see `CITATION.cff`).

## Acknowledgements

Supported by the Generalitat Valenciana, Spain, through the iTENTE project.
