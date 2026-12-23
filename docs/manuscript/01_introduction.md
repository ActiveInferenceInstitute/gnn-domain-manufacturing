# Introduction

Publish paired schedules sharing identical latent faults. The synthetic quality layer must stay separate from the benchmark’s processing times. Check sensitivity to correlated defects.

This paper reports **Manufacturing and quality control** in the GNN program's Distributed scheduling track at stage `Explore`. The motivating question is: **Where is an inspection worth the delay?** The study tests the comparison "Overlay a disclosed defect process on public scheduling instances. Compare periodic inspection, shortest-processing-time dispatch and a rolling optimizer. Hold out job mixes and score escaped defects at matched tardiness." in a bounded local design.

**Research questions and contributions.** The pilot builds: - Four pinned synthetic nine-job two-machine permutation flow-shop mixes (mix 0
  development; mixes 1–3 held out), three named supplier batches per mix
  (`M{mix}-B{0..2}`, 3 jobs each), processing times/due dates fixed separately
  from a latent batch-defect layer.
- Two defect scenarios sharing the same batch-risk rotation `(0.15, 0.50, 0.80)`:
  - `independent`: per-job uniform draw against its batch risk.
  - `batch_correlated`: one batch-level uniform draw flags the entire batch;
    matched marginal risk with stronger within-batch correlation.
- Inspection/rework station between M1 and M2: inspection costs 2 ticks, rework
  for a caught defect costs 3 ticks; uninspected defective jobs escape. Every
  policy receives identical latent fault draws per mix/scenario (certificate in
  `instance.json`).
- 12 policy configurations × 4 mixes × 2 scenarios = **96 rows**:
  - `spt_dispatch`: shortest processing time order, no inspection.
  - `periodic_inspection` (`k=1..4`): SPT order, inspect every k-th job.
  - `rolling_risk_aware` (`mu ∈ {0, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0}`):
    deterministic rollout choosing next job and inspection flag to minimize
    expected escaped risk (batch It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor21x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Where is an inspection worth the delay? |
| Field / program | Industrial operations / Distributed scheduling |
| Mechanism | Infer machine condition and batch quality from durations, inspection results and downstream rework. Route, inspect or reschedule. Prefer timely completion and fewer escaped defects. |
| Comparison | Overlay a disclosed defect process on public scheduling instances. Compare periodic inspection, shortest-processing-time dispatch and a rolling optimizer. Hold out job mixes and score escaped defects at matched tardiness. |
| Data | Pinned job-shop instances and a separate synthetic defect model with named batch IDs, timing and certificate of matched fault draws. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
