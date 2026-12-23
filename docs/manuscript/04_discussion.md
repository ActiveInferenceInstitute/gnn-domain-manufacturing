# Discussion

## What the evidence supports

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

The comparison is bounded by the recorded gate and release boundary: Publish paired schedules sharing identical latent faults. The synthetic quality layer must stay separate from the benchmark’s processing times. Check sensitivity to correlated defects.

## Relation to prior work and program context

The anchors recorded for this study @anchor21x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic pinned two-machine permutation flow shop with a separate all-or-none
batch-defect sensitivity layer; **no public job-shop benchmark or measured
defect/rework records were downloaded**. Processing times and due dates do not
depend on latent faults, and every policy shares identical latent faults per mix
and scenario. No real quality-effect or factory performance claim follows. See
docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Move from a two-machine line to job shops with parallel stations, rework and supplier batches. Jointly schedule production and inspections while a defect source remains hidden. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Manufacturing and quality control is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
