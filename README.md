# ALP-ttbar Toy MC v3.1 — Post-Registration Package

**DOI**: 10.5281/zenodo.24627125
**Pre-Registration DOI**: 10.5281/zenodo.24614000

## Contents

```
├── ALP-ttbar_Toy-MC_v3.1_Post-Registration_..._Results_2026-11-29.pdf
├── README.md                          (this file)
├── generate_v31_postreg.py            (PDF report generator)
├── generate_v31_prereg.py             (pre-registration PDF generator)
├── run_v31_prereg.py                  (experiment runner)
├── v31_prereg_results.json            (full experiment output)
├── v31_prereg_prediction_scorecard.csv (9-prediction verdict table)
├── v31_prereg_inv_a_per_seed.csv      (Investigation A per-seed data)
├── v31_prereg_inv_b_per_seed.csv      (Investigation B per-seed data)
└── frozen/                            (MD5-verified frozen modules)
    ├── endcap_sim.py                  (MD5: 7daa81b2)
    ├── mtag_v24.py                    (MD5: 39451a21)
    └── mtag_v22.py                    (MD5: a687701e)
```

## Requirements

- Python >= 3.9
- numpy, scipy, reportlab, matplotlib
- DejaVu Sans font family (required for PDF generation)
  - Typically pre-installed on Linux (`/usr/share/fonts/truetype/dejavu/`)
  - On macOS/Windows: install the `dejavu-fonts` package or download from
    https://dejavu-fonts.github.io/ and update the font paths in
    `generate_v31_postreg.py` (lines 56–59) to match the installed location

Install Python dependencies:
```bash
pip install numpy scipy reportlab matplotlib
```

## Running the Experiment

```bash
python run_v31_prereg.py
```

This reproduces the full v3.1 experiment (50 seeds × 2 investigations).
Output: `v31_prereg_results.json` and CSV files.

## Regenerating the PDF Report

```bash
python generate_v31_postreg.py
```

Requires `v31_prereg_results.json` and all CSV files to be present.

## Frozen Module Verification

The runner automatically verifies MD5 checksums of the three frozen modules
before execution. These modules are identical to the versions registered in
the v3.0 post-registration (DOI: 10.5281/zenodo.24581149).

## PDF SHA-256

The hash below is for the distributed PDF included in this ZIP archive.
Regenerating the PDF locally may produce identical content but a different
hash due to embedded timestamps and font-path differences.

```
eeb46f0b87746c4c34144631283c300fd2fb05a7574358f7beeeb33b5184694a
```

## Checklist

- [ ] Verify frozen module checksums match v3.0 DOI deposit
- [ ] Run experiment: `python run_v31_prereg.py`
- [ ] Regenerate PDF: `python generate_v31_postreg.py`
- [ ] Verify PDF SHA-256 matches the hash above
- [ ] Compare prediction scorecard verdicts with pre-registration
