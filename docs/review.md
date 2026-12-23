# Protocol, review and gate disposition

- **Question:** Where is an inspection worth the delay?
- **Pinned synthetic protocol:** four 9-job two-machine permutation flow-shop
  mixes (mix 0 development, mixes 1–3 held out), three named supplier batches
  per mix (risk rotation 0.15/0.50/0.80), separate latent-defect layer with
  `independent` and `batch_correlated` scenarios, inspection 2 ticks, rework 3
  ticks, 12 configurations (SPT no inspection; periodic k=1..4; rolling
  risk-aware mu grid) × 4 mixes × 2 scenarios = 96 rows. Predefined mean
  tardiness budget per mix = 80.0. All policies share identical latent faults
  per mix/scenario.
- **Gate satisfied locally:** all 96 schedules feasible under an independent
  validator; matched latent faults across policies; two known schedules (SPT,
  periodic k=2) replayed exactly; escaped defects compared within the
  predefined tardiness budget for all mixes and held-out mixes; correlated
  defect sensitivity present; deterministic replay.
- **Findings:** at the 80-unit mean tardiness budget, SPT dispatch leaves
  4.50 escaped defects per mix (independent) / 3.00 (correlated), rolling
  risk-aware reduces escapes to 0.75 / 0.50 within budget, and periodic
  inspection cannot meet the budget at any tested frequency (best 91.25 / 87.25
  tardiness). Inspecting every job catches all defects but costs 94.00 / 88.00
  tardiness. Correlation changes which rolling mu is best and slightly lowers
  within-budget escapes.
- **Out of scope:** public job-shop benchmark instances, measured defect/rework
  records, parallel stations, multi-stage rework, noisy inspection, multiple
  correlated batch shocks, adaptive due dates.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved; synthetic defect layer separate from processing times.
