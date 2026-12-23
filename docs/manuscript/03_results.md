# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic two-machine flow-shop pilot for GNN Research Study 21. No remote write or public release occurred.

## Gate checks

- Rows **96**; all schedules feasible: **True**; matched latent faults across policies: **True**.
- Two feasible schedules replayed and matched to records: **True**; predefined mean tardiness budget per mix: **80.0**; within-budget candidates exist: **True**.
- Defect scenarios: **independent, batch_correlated**; correlated sensitivity present: **True**.

## Configuration summaries (mean over 4 mixes; escaped defects per mix)

| Scenario | Config | Mean tardiness | Mean escaped/mix | Mean inspections | Mean makespan |
|---|---|---:|---:|---:|---:|
| independent | spt_dispatch | 72.25 | 4.50 | 0.00 | 64.25 |
| independent | periodic_k1 | 94.00 | 0.00 | 9.00 | 69.00 |
| independent | periodic_k2 | 91.25 | 2.25 | 5.00 | 68.50 |
| independent | periodic_k3 | 92.00 | 2.50 | 3.00 | 68.50 |
| independent | periodic_k4 | 91.25 | 3.00 | 3.00 | 68.50 |
| independent | rolling_mu_0.0 | 98.50 | 0.00 | 9.00 | 67.75 |
| independent | rolling_mu_0.02 | 95.75 | 0.00 | 9.00 | 67.75 |
| independent | rolling_mu_0.05 | 87.50 | 0.50 | 8.00 | 66.50 |
| independent | rolling_mu_0.1 | 78.50 | 0.75 | 7.00 | 66.50 |
| independent | rolling_mu_0.2 | 73.25 | 1.25 | 6.25 | 66.00 |
| independent | rolling_mu_0.5 | 73.50 | 1.50 | 5.50 | 65.75 |
| independent | rolling_mu_1.0 | 73.50 | 1.50 | 5.50 | 65.75 |
| batch_correlated | spt_dispatch | 72.25 | 3.00 | 0.00 | 64.25 |
| batch_correlated | periodic_k1 | 88.00 | 0.00 | 9.00 | 67.75 |
| batch_correlated | periodic_k2 | 87.25 | 1.50 | 5.00 | 67.75 |
| batch_correlated | periodic_k3 | 88.00 | 1.75 | 3.00 | 67.75 |
| batch_correlated | periodic_k4 | 87.25 | 2.25 | 3.00 | 67.75 |
| batch_correlated | rolling_mu_0.0 | 88.25 | 0.00 | 9.00 | 67.75 |
| batch_correlated | rolling_mu_0.02 | 88.25 | 0.00 | 9.00 | 67.75 |
| batch_correlated | rolling_mu_0.05 | 76.25 | 0.50 | 8.00 | 65.50 |
| batch_correlated | rolling_mu_0.1 | 76.25 | 0.50 | 6.75 | 65.75 |
| batch_correlated | rolling_mu_0.2 | 75.50 | 0.50 | 6.50 | 66.25 |
| batch_correlated | rolling_mu_0.5 | 75.75 | 1.00 | 5.50 | 65.75 |
| batch_correlated | rolling_mu_1.0 | 75.75 | 1.00 | 5.50 | 65.75 |

## Matched tardiness budget comparison

Eligible configurations have mean total tardiness per mix <= **80.0**; best within-budget configuration per family minimizes mean escaped defects per mix.

| Scenario | Split | Family | Within-budget best | Mean tardiness | Mean escaped/mix | Mean inspections |
|---|---|---|---|---:|---:|---:|
| independent | all mixes | spt_dispatch | spt_dispatch | 72.25 | 4.50 | 0.00 |
| independent | all mixes | periodic_inspection | none within budget (lowest periodic_k2) | 91.25 | 2.25 | 5.00 |
| independent | all mixes | rolling_risk_aware | rolling_mu_0.1 | 78.50 | 0.75 | 7.00 |
| independent | held-out mixes | spt_dispatch | spt_dispatch | 66.00 | 4.33 | 0.00 |
| independent | held-out mixes | periodic_inspection | none within budget (lowest periodic_k2) | 82.67 | 2.33 | 5.00 |
| independent | held-out mixes | rolling_risk_aware | rolling_mu_0.1 | 75.00 | 1.00 | 7.00 |
| batch_correlated | all mixes | spt_dispatch | spt_dispatch | 72.25 | 3.00 | 0.00 |
| batch_correlated | all mixes | periodic_inspection | none within budget (lowest periodic_k2) | 87.25 | 1.50 | 5.00 |
| batch_correlated | all mixes | rolling_risk_aware | rolling_mu_0.2 | 75.50 | 0.50 | 6.50 |
| batch_correlated | held-out mixes | spt_dispatch | spt_dispatch | 66.00 | 4.00 | 0.00 |
| batch_correlated | held-out mixes | periodic_inspection | none within budget (lowest periodic_k2) | 82.67 | 2.00 | 5.00 |
| batch_correlated | held-out mixes | rolling_risk_aware | rolling_mu_0.05 | 73.67 | 0.67 | 8.33 |

## Known schedule replay (development mix, independent scenario)

| Schedule | Feasible | Tardiness | Inspections | Caught | Escaped | Latent |
|---|---|---:|---:|---:|---:|---:|
| spt_dispatch | True | 91 | 0 | 0 | 5 | 5 |
| periodic_k2 | True | 117 | 5 | 3 | 2 | 5 |

## Interpretation boundary

Synthetic pinned two-machine permutation flow shop with a separate all-or-none batch-defect sensitivity layer; no public job-shop benchmark or measured defect/rework records were downloaded. Processing times and due dates do not depend on latent faults, and every policy shares identical latent faults per mix and scenario. No real quality-effect or factory performance claim follows.
