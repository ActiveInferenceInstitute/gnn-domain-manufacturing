"""Two-machine flow shop with a separate latent batch-defect layer for Study 21."""

from __future__ import annotations

import math
import random

MIXES = 4
DEV_MIX = 0
HELD_OUT_MIXES = (1, 2, 3)
JOBS_PER_MIX = 9
BATCH_SIZE = 3
BATCHES = JOBS_PER_MIX // BATCH_SIZE
INSPECTION_TIME = 2.0
REWORK_TIME = 3.0
PRIOR_RATE = 0.25
PRIOR_STRENGTH = 2.0
SEED_BASE = 21000
BATCH_RISK_ROTATION = (0.15, 0.50, 0.80)
SCENARIOS = ("independent", "batch_correlated")
TARDINESS_BUDGET = 80.0
MU_GRID = (0.0, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
PERIOD_GRID = (1, 2, 3, 4)
FAMILIES = ("spt_dispatch", "periodic_inspection", "rolling_risk_aware")


def make_instance(mix: int) -> dict:
    """Build a pinned synthetic flow-shop mix plus its separate hidden defect layer."""
    if not 0 <= mix < MIXES:
        raise ValueError(f"Unknown mix {mix}")
    rng = random.Random(SEED_BASE + mix * 97)
    p1 = [rng.randint(2, 8) for _ in range(JOBS_PER_MIX)]
    p2 = [rng.randint(3, 9) for _ in range(JOBS_PER_MIX)]
    batch_risks = [BATCH_RISK_ROTATION[(mix + batch) % len(BATCH_RISK_ROTATION)] for batch in range(BATCHES)]
    average = (sum(p1) + sum(p2)) / JOBS_PER_MIX
    due = [
        int(round(2.2 * average + 0.6 * (p1[job] + p2[job]) + rng.randint(-3, 3)))
        for job in range(JOBS_PER_MIX)
    ]
    jobs = [
        {
            "job_id": job,
            "batch_id": f"M{mix}-B{job // BATCH_SIZE}",
            "batch_index": job // BATCH_SIZE,
            "p1": p1[job],
            "p2": p2[job],
            "due": due[job],
        }
        for job in range(JOBS_PER_MIX)
    ]
    # Defect draws are independent of processing-time draws and are shared by every policy.
    fault_rng = random.Random(SEED_BASE + 5000 + mix * 97)
    u_job = [fault_rng.random() for _ in range(JOBS_PER_MIX)]
    u_batch = [fault_rng.random() for _ in range(BATCHES)]
    independent = [u_job[job] < batch_risks[job // BATCH_SIZE] for job in range(JOBS_PER_MIX)]
    flagged_batch = [u_batch[batch] < batch_risks[batch] for batch in range(BATCHES)]
    correlated = [flagged_batch[job // BATCH_SIZE] for job in range(JOBS_PER_MIX)]
    return {
        "mix": mix,
        "split": "development" if mix == DEV_MIX else "held_out",
        "processing": {"jobs": jobs},
        "defect_process": {
            "scenarios": list(SCENARIOS),
            "batch_risks": batch_risks,
            "draws": {"job_uniform": u_job, "batch_uniform": u_batch},
            "latent_defects": {
                "independent": independent,
                "batch_correlated": correlated,
            },
            "note": "latent fault draws are separate from processing times/due dates and identical across all policies",
        },
    }


def policy_configs() -> list[dict]:
    configs = [{"config": "spt_dispatch", "policy": "spt_dispatch", "family": "spt_dispatch", "parameter": None}]
    for period in PERIOD_GRID:
        configs.append(
            {
                "config": f"periodic_k{period}",
                "policy": "periodic_inspection",
                "family": "periodic_inspection",
                "parameter": period,
            }
        )
    for mu in MU_GRID:
        configs.append(
            {
                "config": f"rolling_mu_{mu}",
                "policy": "rolling_risk_aware",
                "family": "rolling_risk_aware",
                "parameter": mu,
            }
        )
    return configs


def _job_map(instance: dict) -> dict[int, dict]:
    return {job["job_id"]: job for job in instance["processing"]["jobs"]}


def spt_order(instance: dict) -> list[int]:
    jobs = _job_map(instance)
    return sorted(
        jobs,
        key=lambda job_id: (jobs[job_id]["p1"] + jobs[job_id]["p2"], jobs[job_id]["p1"], job_id),
    )


def run_schedule(instance: dict, order: list[int], inspected: set[int], faults: list[bool]) -> dict:
    """Deterministic two-machine permutation schedule with an inspection/rework station between M1 and M2."""
    jobs = _job_map(instance)
    m1 = 0.0
    m2 = 0.0
    inspection_available = 0.0
    caught = 0
    escaped = 0
    total_tardiness = 0.0
    makespan = 0.0
    inspection_delay = 0.0
    completions: dict[int, float] = {}
    for job_id in order:
        job = jobs[job_id]
        c1 = m1 + job["p1"]
        m1 = c1
        if job_id in inspected:
            ready = max(c1, inspection_available) + INSPECTION_TIME
            inspection_delay += INSPECTION_TIME
            if faults[job_id]:
                ready += REWORK_TIME
                caught += 1
                inspection_delay += REWORK_TIME
            inspection_available = ready
        else:
            ready = c1
            if faults[job_id]:
                escaped += 1
        c2 = max(ready, m2) + job["p2"]
        m2 = c2
        completions[job_id] = c2
        total_tardiness += max(0.0, c2 - job["due"])
        makespan = max(makespan, c2)
    return {
        "total_tardiness": total_tardiness,
        "mean_tardiness": total_tardiness / len(order),
        "makespan": makespan,
        "caught": caught,
        "escaped": escaped,
        "inspections": len(inspected),
        "inspection_delay": inspection_delay,
        "completion_times": [completions[job_id] for job_id in sorted(completions)],
    }


def periodic_schedule(instance: dict, period: int) -> tuple[list[int], list[int]]:
    order = spt_order(instance)
    inspected = [job_id for position, job_id in enumerate(order) if position % period == 0]
    return order, inspected


def rolling_schedule(instance: dict, faults: list[bool], mu: float) -> tuple[list[int], list[int]]:
    """Risk-aware rollout over batch posteriors; inspection outcomes update the batch risk estimate."""
    jobs = _job_map(instance)
    inspections_per_batch = [0] * BATCHES
    caught_per_batch = [0] * BATCHES

    def risk_hat(batch_index: int) -> float:
        return (PRIOR_RATE * PRIOR_STRENGTH + caught_per_batch[batch_index]) / (
            PRIOR_STRENGTH + inspections_per_batch[batch_index]
        )

    prefix: list[tuple[int, bool]] = []
    remaining = list(range(JOBS_PER_MIX))
    no_faults = [False] * JOBS_PER_MIX
    while remaining:
        best = None
        for job_id in remaining:
            for do_inspect in (False, True):
                candidate_prefix = prefix + [(job_id, do_inspect)]
                rest = [other for other in remaining if other != job_id]
                rest_sorted = sorted(
                    rest,
                    key=lambda other: (
                        jobs[other]["p1"] + jobs[other]["p2"],
                        jobs[other]["p1"],
                        other,
                    ),
                )
                full = candidate_prefix + [(other, False) for other in rest_sorted]
                order = [entry for entry, _ in full]
                inspected = {entry for entry, flag in full if flag}
                schedule = run_schedule(instance, order, inspected, no_faults)
                expected_escaped = sum(
                    risk_hat(jobs[entry]["batch_index"]) for entry, flag in candidate_prefix if not flag
                ) + sum(risk_hat(jobs[other]["batch_index"]) for other in rest_sorted)
                objective = expected_escaped + mu * schedule["total_tardiness"]
                key = (
                    objective,
                    schedule["total_tardiness"],
                    job_id,
                    0 if do_inspect else 1,
                )
                if best is None or key < best[0]:
                    best = (key, job_id, do_inspect)
        assert best is not None
        _, chosen, inspect_flag = best
        prefix.append((chosen, inspect_flag))
        remaining.remove(chosen)
        if inspect_flag:
            batch_index = jobs[chosen]["batch_index"]
            inspections_per_batch[batch_index] += 1
            if faults[chosen]:
                caught_per_batch[batch_index] += 1
    order = [entry for entry, _ in prefix]
    inspected = [entry for entry, flag in prefix if flag]
    return order, inspected


def schedule_for_config(instance: dict, scenario: str, config: dict) -> tuple[list[int], list[int]]:
    faults = instance["defect_process"]["latent_defects"][scenario]
    if config["policy"] == "spt_dispatch":
        return spt_order(instance), []
    if config["policy"] == "periodic_inspection":
        return periodic_schedule(instance, int(config["parameter"]))
    if config["policy"] == "rolling_risk_aware":
        return rolling_schedule(instance, faults, float(config["parameter"]))
    raise ValueError(f"Unknown policy {config['policy']}")


def simulate_config(instance: dict, scenario: str, config: dict) -> dict:
    faults = instance["defect_process"]["latent_defects"][scenario]
    order, inspected = schedule_for_config(instance, scenario, config)
    metrics = run_schedule(instance, order, set(inspected), faults)
    latent = sum(1 for value in faults if value)
    record = {
        "mix": instance["mix"],
        "split": instance["split"],
        "scenario": scenario,
        "config": config["config"],
        "family": config["family"],
        "parameter": config["parameter"],
        "order": order,
        "inspected_jobs": sorted(inspected),
        "latent_defects": latent,
        **metrics,
    }
    record["feasible"] = validate_schedule(instance, scenario, record)
    return record


def validate_schedule(instance: dict, scenario: str, record: dict) -> bool:
    """Independently recompute and check a schedule record for feasibility and exact metrics."""
    jobs = _job_map(instance)
    order = record.get("order")
    inspected_list = record.get("inspected_jobs")
    if not isinstance(order, list) or not isinstance(inspected_list, list):
        return False
    if len(order) != JOBS_PER_MIX or sorted(order) != list(range(JOBS_PER_MIX)):
        return False
    if len(set(inspected_list)) != len(inspected_list):
        return False
    inspected = set(inspected_list)
    if not inspected.issubset(set(order)):
        return False
    faults = instance["defect_process"]["latent_defects"][scenario]
    m1 = m2 = station = 0.0
    caught = escaped = 0
    total_tardiness = 0.0
    makespan = 0.0
    delay = 0.0
    completions: dict[int, float] = {}
    for job_id in order:
        job = jobs[job_id]
        c1 = m1 + job["p1"]
        m1 = c1
        if job_id in inspected:
            ready = max(c1, station) + INSPECTION_TIME
            delay += INSPECTION_TIME
            if faults[job_id]:
                ready += REWORK_TIME
                delay += REWORK_TIME
                caught += 1
            station = ready
        else:
            ready = c1
            if faults[job_id]:
                escaped += 1
        c2 = max(ready, m2) + job["p2"]
        m2 = c2
        completions[job_id] = c2
        total_tardiness += max(0.0, c2 - job["due"])
        makespan = max(makespan, c2)
    completion_times = [completions[job_id] for job_id in sorted(completions)]
    if not all(math.isfinite(value) for value in completion_times):
        return False
    checks = {
        "total_tardiness": total_tardiness,
        "makespan": makespan,
        "caught": caught,
        "escaped": escaped,
        "inspections": len(inspected),
        "inspection_delay": delay,
    }
    for key, value in checks.items():
        if key in ("caught", "escaped", "inspections"):
            if record.get(key) != value:
                return False
        elif abs(float(record.get(key, -1e9)) - value) > 1e-9:
            return False
    if record.get("completion_times") != completion_times:
        if len(record.get("completion_times", [])) != len(completion_times):
            return False
        if any(abs(a - b) > 1e-9 for a, b in zip(record["completion_times"], completion_times)):
            return False
    return True
