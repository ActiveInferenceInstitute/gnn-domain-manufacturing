# Manufacturing and quality control: where is an inspection worth the delay?

[Read the paper](paper/gnn-domain-manufacturing.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-manufacturing/tree/v2026.12.23)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25580539](https://doi.org/10.5281/zenodo.25580539) · [Concept DOI 10.5281/zenodo.25580538](https://doi.org/10.5281/zenodo.25580538) · [Zenodo record 25580539](https://zenodo.org/records/25580539) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.manufacturing-quality-inspection-delay) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-manufacturing/releases/tag/v2026.12.23) · [Offline HTML](paper/gnn-domain-manufacturing.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-manufacturing/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25580539](https://doi.org/10.5281/zenodo.25580539) · Source release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-manufacturing/tree/v2026.12.23).** Publication-ready manuscript for Manufacturing and quality control in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Where is an inspection worth the delay?

## Findings

- **Gate passes:** 96 rows all feasible; matched latent faults across all
  policies; two known schedules (SPT and periodic k=2) replayed exactly and
  feasible; matched-tardiness comparison computed; within-budget candidates
  exist; correlated-defect sensitivity present.
- **Predefined budget:** mean total tardiness per mix ≤ **80.0**.
  - **Independent, all 4 mixes:** SPT 72.25 tardiness / 4.50 escaped per mix
    (0 inspections); periodic inspection has **no configuration within budget**
    (lowest tardiness 91.25, 2.25 escaped at k=2); rolling best within budget
    `mu=0.1`: **78.50 tardiness / 0.75 escaped** (7.0 inspections).
  - **Independent, held-out mixes 1–3:** SPT 66.00 / 4.33 escaped; periodic
    none within budget (lowest 82.67 / 2.33 escaped); rolling `mu=0.1`: 75.00 /
    **1.00 escaped** per mix (7.0 inspections).
  - **Batch-correlated, all mixes:** SPT 72.25 / 3.00 escaped; periodic none
    within budget (lowest 87.25 / 1.50 escaped); rolling `mu=0.2`: 75.50 /
    **0.50 escaped** per mix (6.5 inspections).
  - **Batch-correlated, held-out mixes:** SPT 66.00 / 4.00 escaped; periodic
    none within budget (lowest 82.67 / 2.00 escaped); rolling `mu=0.05`: 73.67 /
    **0.67 escaped** per mix (8.33 inspections).
- **Full inspection tradeoff:** periodic `k=1` catches all defects (0 escaped,
  9.0 inspections) but costs 94.00 independent / 88.00 correlated mean
  tardiness, above budget; rolling `mu=0` also catches all at 98.50 / 88.25.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-manufacturing.pdf`, `paper/gnn-domain-manufacturing.html` and `paper/receipt.json`.

## Scope and boundary

Publish paired schedules sharing identical latent faults. The synthetic quality layer must stay separate from the benchmark’s processing times. Check sensitivity to correlated defects.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
