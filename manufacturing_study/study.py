"""Reproducible exploratory pilot for Study 21 (manufacturing and quality)."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    BATCH_RISK_ROTATION,
    BATCHES,
    BATCH_SIZE,
    DEV_MIX,
    FAMILIES,
    HELD_OUT_MIXES,
    INSPECTION_TIME,
    JOBS_PER_MIX,
    MIXES,
    MU_GRID,
    PERIOD_GRID,
    PRIOR_RATE,
    PRIOR_STRENGTH,
    REWORK_TIME,
    SCENARIOS,
    SEED_BASE,
    TARDINESS_BUDGET,
    make_instance,
    policy_configs,
    simulate_config,
    validate_schedule,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_value(value: Any) -> str:
    return hashlib.sha256(json_bytes(value)).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "manufacturing-pilot-protocol/v1",
        "study": "GNN Research Study 21: Manufacturing and quality control",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic two-machine flow-shop pilot only. No remote writes, publication, merge or deposit. No real quality-effect or factory performance claim. Synthetic quality layer is kept separate from pinned processing times.",
        "pinned_instance": {
            "mixes": MIXES,
            "development_mix": DEV_MIX,
            "held_out_mixes": list(HELD_OUT_MIXES),
            "jobs_per_mix": JOBS_PER_MIX,
            "batches_per_mix": BATCHES,
            "batch_size": BATCH_SIZE,
            "processing_time_fields": "p1, p2, due (synthetic pinned two-machine flow shop)",
            "seed_base": SEED_BASE,
            "p1_range": [2, 8],
            "p2_range": [3, 9],
            "due_formula": "round(2.2 * mean(p1+p2) + 0.6*(p1+p2) + uniform(-3,3)); pinned in instance.json",
            "job_shop_benchmark_note": "No public job-shop benchmark file was downloaded; this is a disclosed synthetic pinned flow-shop instance with named batch IDs.",
        },
        "defect_process": {
            "separate_layer": True,
            "description": "Latent defects live only in defect_process; processing times and due dates do not depend on latent faults, and every policy receives identical latent faults per (mix, scenario).",
            "batch_risk_rotation": list(BATCH_RISK_ROTATION),
            "scenarios": {
                "independent": "job uniform draw < its batch risk; named supplier batch risk applies per job",
                "batch_correlated": "single batch uniform draw < batch risk flags the whole batch; matched marginal risk and stronger within-batch correlation",
            },
            "certificate": "instance.json contains job/batch draws and the latent defect vector for both scenarios for every mix",
        },
        "inspection_model": {
            "inspection_time": INSPECTION_TIME,
            "rework_time": REWORK_TIME,
            "station": "single inspection/rework station between M1 and M2; inspected defective jobs are caught and incur rework time; uninspected defective jobs escape",
            "tardiness": "sum over jobs of max(0, C2_job - due_job)",
        },
        "policies": {
            "spt_dispatch": "SPT order by (p1+p2, p1, id); no inspection",
            "periodic_inspection": f"SPT order; inspect every k-th job starting at position 0 for k in {list(PERIOD_GRID)}",
            "rolling_risk_aware": f"deterministic rollout: at each step choose next job and inspect flag minimizing expected escaped risk (batch posterior) + mu * tardiness of prefix + SPT remainder; mu in {list(MU_GRID)}; prior {PRIOR_RATE} strength {PRIOR_STRENGTH}; inspection outcome reveals batch defect status and updates posterior",
        },
        "matched_tardiness_budget": {
            "mean_total_tardiness_per_mix": TARDINESS_BUDGET,
            "rule": "For each scenario and split (all 4 mixes, and held-out mixes 1-3), configurations with mean total tardiness <= budget are eligible and the best within-budget configuration per family minimizes mean escaped defects per mix (tie-break lower tardiness, then config name).",
        },
        "gate_checks": "small pinned instance replays at least two feasible schedules, all schedules independently validated, matched latent faults across all policies, and escaped defects compared within the predefined tardiness budget; deterministic replay.",
        "limitations": [
            "Synthetic 9-job two-machine permutation flow shop; no public job-shop benchmark instance was downloaded.",
            "Only two machines and a single inspection station; no parallel stations, multi-stage rework or due-date quoting dynamics.",
            "Batch risk prior is shared across batches in the policy; outcomes are noiseless inspections of the latent fault status.",
            "Four job mixes (one development, three held out); no measured defect/rework records and no real quality-effect claim.",
            "Inspection decisions are deterministic one-step rollouts; correlated-defect scenario is an all-or-none batch flag.",
        ],
    }


def collect_instance_payload() -> dict[str, Any]:
    instances = [make_instance(mix) for mix in range(MIXES)]
    fault_certificate = {
        f"mix{mix}": {
            "split": instances[mix]["split"],
            "processing_sha256": sha256_value(instances[mix]["processing"]),
            "defect_process_sha256": sha256_value(instances[mix]["defect_process"]),
            "latent_defects": instances[mix]["defect_process"]["latent_defects"],
            "latent_counts": {
                scenario: sum(instances[mix]["defect_process"]["latent_defects"][scenario])
                for scenario in SCENARIOS
            },
        }
        for mix in range(MIXES)
    }
    return {
        "schema": "manufacturing-pilot-instance/v1",
        "note": "Pinned synthetic two-machine flow shop with a separate hidden batch-defect layer. All policies share identical latent faults per mix/scenario.",
        "instances": instances,
        "certificate": {
            "fault_certificate": fault_certificate,
            "fault_certificate_sha256": sha256_value(fault_certificate),
            "processing_layer_separate": True,
        },
    }


def run_all() -> list[dict[str, Any]]:
    rows = []
    configs = policy_configs()
    for mix in range(MIXES):
        instance = make_instance(mix)
        for scenario in SCENARIOS:
            for config in configs:
                rows.append(simulate_config(instance, scenario, config))
    return rows


def _split_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n_mixes": len(rows),
        "mean_total_tardiness": round(statistics.fmean(r["total_tardiness"] for r in rows), 9),
        "mean_makespan": round(statistics.fmean(r["makespan"] for r in rows), 9),
        "mean_inspections": round(statistics.fmean(r["inspections"] for r in rows), 9),
        "mean_inspection_delay": round(statistics.fmean(r["inspection_delay"] for r in rows), 9),
        "total_latent_defects": sum(r["latent_defects"] for r in rows),
        "total_caught": sum(r["caught"] for r in rows),
        "total_escaped": sum(r["escaped"] for r in rows),
        "mean_escaped_per_mix": round(statistics.fmean(r["escaped"] for r in rows), 9),
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    configs = policy_configs()
    by_scenario: dict[str, Any] = {}
    for scenario in SCENARIOS:
        selected = [r for r in rows if r["scenario"] == scenario]
        config_summaries: dict[str, Any] = {}
        for config in configs:
            name = config["config"]
            cfg_rows = [r for r in selected if r["config"] == name]
            config_summaries[name] = {
                "policy": config["policy"],
                "family": config["family"],
                "parameter": config["parameter"],
                "all": _split_summary(cfg_rows),
                "development": _split_summary([r for r in cfg_rows if r["split"] == "development"]),
                "held_out": _split_summary([r for r in cfg_rows if r["split"] == "held_out"]),
            }
        matched_budget: dict[str, Any] = {}
        for split in ("all", "held_out"):
            split_rows = [r for r in selected if split == "all" or r["split"] == split]
            families: dict[str, Any] = {}
            for family in FAMILIES:
                entries = []
                for config in [c for c in configs if c["family"] == family]:
                    cfg_rows = [r for r in split_rows if r["config"] == config["config"]]
                    mean_tardiness = statistics.fmean(r["total_tardiness"] for r in cfg_rows)
                    mean_escaped = statistics.fmean(r["escaped"] for r in cfg_rows)
                    mean_inspections = statistics.fmean(r["inspections"] for r in cfg_rows)
                    entries.append(
                        {
                            "config": config["config"],
                            "parameter": config["parameter"],
                            "mean_total_tardiness": round(mean_tardiness, 9),
                            "mean_escaped_per_mix": round(mean_escaped, 9),
                            "mean_inspections": round(mean_inspections, 9),
                            "within_budget": mean_tardiness <= TARDINESS_BUDGET + 1e-9,
                        }
                    )
                feasible = [entry for entry in entries if entry["within_budget"]]
                best = (
                    min(feasible, key=lambda e: (e["mean_escaped_per_mix"], e["mean_total_tardiness"], e["config"]))
                    if feasible
                    else None
                )
                lowest_tardiness = min(
                    entries,
                    key=lambda e: (e["mean_total_tardiness"], e["mean_escaped_per_mix"], e["config"]),
                )
                families[family] = {
                    "configs": entries,
                    "within_budget_best": best,
                    "lowest_tardiness": lowest_tardiness,
                }
            matched_budget[split] = {"budget": TARDINESS_BUDGET, "families": families}
        by_scenario[scenario] = {
            "configs": config_summaries,
            "matched_budget": matched_budget,
        }

    matched_faults = True
    for mix in range(MIXES):
        instance = make_instance(mix)
        for scenario in SCENARIOS:
            faults = instance["defect_process"]["latent_defects"][scenario]
            latent = sum(1 for value in faults if value)
            mix_rows = [r for r in rows if r["mix"] == mix and r["scenario"] == scenario]
            if len({r["latent_defects"] for r in mix_rows}) != 1:
                matched_faults = False
            if not mix_rows or mix_rows[0]["latent_defects"] != latent:
                matched_faults = False
            if any(r["caught"] + r["escaped"] != latent for r in mix_rows):
                matched_faults = False

    dev_instance = make_instance(DEV_MIX)
    dev_rows = {
        r["config"]: r
        for r in rows
        if r["mix"] == DEV_MIX and r["scenario"] == "independent"
    }
    spt_row = dev_rows["spt_dispatch"]
    periodic_row = dev_rows["periodic_k2"]
    spt_replay = simulate_config(
        dev_instance,
        "independent",
        next(c for c in configs if c["config"] == "spt_dispatch"),
    )
    periodic_replay = simulate_config(
        dev_instance,
        "independent",
        next(c for c in configs if c["config"] == "periodic_k2"),
    )
    known_schedule_checks = {
        "mix": DEV_MIX,
        "scenario": "independent",
        "trial": "pinned synthetic flow-shop mix 0 with independent latent defects",
        "schedules": {
            "spt_dispatch": {
                key: spt_row[key]
                for key in (
                    "order",
                    "inspected_jobs",
                    "total_tardiness",
                    "makespan",
                    "inspections",
                    "caught",
                    "escaped",
                    "latent_defects",
                    "feasible",
                )
            },
            "periodic_k2": {
                key: periodic_row[key]
                for key in (
                    "order",
                    "inspected_jobs",
                    "total_tardiness",
                    "makespan",
                    "inspections",
                    "caught",
                    "escaped",
                    "latent_defects",
                    "feasible",
                )
            },
        },
        "two_schedules_feasible": bool(
            spt_row["feasible"]
            and periodic_row["feasible"]
            and validate_schedule(dev_instance, "independent", spt_row)
            and validate_schedule(dev_instance, "independent", periodic_row)
        ),
        "replay_matches_recorded": bool(
            {k: v for k, v in spt_replay.items() if k != "feasible"} == {k: v for k, v in spt_row.items() if k != "feasible"}
            and {k: v for k, v in periodic_replay.items() if k != "feasible"}
            == {k: v for k, v in periodic_row.items() if k != "feasible"}
        ),
        "matched_faults_on_known_trial": bool(
            spt_row["latent_defects"] == periodic_row["latent_defects"]
            and spt_row["latent_defects"] == sum(dev_instance["defect_process"]["latent_defects"]["independent"])
        ),
    }

    within_budget_candidates_exist = all(
        by_scenario[scenario]["matched_budget"][split]["families"][family]["within_budget_best"] is not None
        for scenario in SCENARIOS
        for split in ("all", "held_out")
        for family in ("spt_dispatch", "rolling_risk_aware")
    )
    all_feasible = all(r["feasible"] for r in rows)
    gate = {
        "rows": len(rows),
        "all_schedules_feasible": all_feasible,
        "matched_latent_faults_across_policies": matched_faults,
        "two_feasible_schedules_replayed": bool(
            known_schedule_checks["two_schedules_feasible"] and known_schedule_checks["replay_matches_recorded"]
        ),
        "matched_faults_on_known_trial": known_schedule_checks["matched_faults_on_known_trial"],
        "tardiness_budget": TARDINESS_BUDGET,
        "matched_tardiness_comparison_computed": all(
            split in by_scenario[scenario]["matched_budget"]
            for scenario in SCENARIOS
            for split in ("all", "held_out")
        ),
        "within_budget_candidates_exist": within_budget_candidates_exist,
        "scenarios": list(SCENARIOS),
        "correlated_defect_sensitivity_present": all(
            any(r["mix"] == mix and r["scenario"] == "batch_correlated" for r in rows)
            for mix in range(MIXES)
        ),
    }
    gate["pilot_gate_satisfied"] = bool(
        all_feasible
        and matched_faults
        and gate["two_feasible_schedules_replayed"]
        and gate["matched_faults_on_known_trial"]
        and gate["matched_tardiness_comparison_computed"]
        and within_budget_candidates_exist
        and gate["correlated_defect_sensitivity_present"]
    )
    return {
        "schema": "manufacturing-pilot-analysis/v1",
        "unit_of_analysis": "synthetic 9-job two-machine flow-shop schedule (4 mixes x 2 defect scenarios x 12 policy configurations = 96 rows)",
        "by_scenario": by_scenario,
        "known_schedule_checks": known_schedule_checks,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Manufacturing and quality control pilot",
        "",
        "Local exploratory synthetic two-machine flow-shop pilot for GNN Research Study 21. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Rows **{gate['rows']}**; all schedules feasible: **{gate['all_schedules_feasible']}**; matched latent faults across policies: **{gate['matched_latent_faults_across_policies']}**.",
        f"- Two feasible schedules replayed and matched to records: **{gate['two_feasible_schedules_replayed']}**; predefined mean tardiness budget per mix: **{gate['tardiness_budget']:.1f}**; within-budget candidates exist: **{gate['within_budget_candidates_exist']}**.",
        f"- Defect scenarios: **{', '.join(gate['scenarios'])}**; correlated sensitivity present: **{gate['correlated_defect_sensitivity_present']}**.",
        "",
        "## Configuration summaries (mean over 4 mixes; escaped defects per mix)",
        "",
        "| Scenario | Config | Mean tardiness | Mean escaped/mix | Mean inspections | Mean makespan |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for scenario in SCENARIOS:
        for config_name, record in analysis["by_scenario"][scenario]["configs"].items():
            summary = record["all"]
            lines.append(
                f"| {scenario} | {config_name} | {summary['mean_total_tardiness']:.2f} | "
                f"{summary['mean_escaped_per_mix']:.2f} | {summary['mean_inspections']:.2f} | "
                f"{summary['mean_makespan']:.2f} |"
            )
    lines.extend(
        [
            "",
            "## Matched tardiness budget comparison",
            "",
            f"Eligible configurations have mean total tardiness per mix <= **{TARDINESS_BUDGET:.1f}**; best within-budget configuration per family minimizes mean escaped defects per mix.",
            "",
            "| Scenario | Split | Family | Within-budget best | Mean tardiness | Mean escaped/mix | Mean inspections |",
            "|---|---|---|---|---:|---:|---:|",
        ]
    )
    labels = {"all": "all mixes", "held_out": "held-out mixes"}
    for scenario in SCENARIOS:
        for split in ("all", "held_out"):
            for family in FAMILIES:
                family_data = analysis["by_scenario"][scenario]["matched_budget"][split]["families"][family]
                best = family_data["within_budget_best"]
                if best is None:
                    lowest = family_data["lowest_tardiness"]
                    lines.append(
                        f"| {scenario} | {labels[split]} | {family} | none within budget (lowest {lowest['config']}) | "
                        f"{lowest['mean_total_tardiness']:.2f} | {lowest['mean_escaped_per_mix']:.2f} | {lowest['mean_inspections']:.2f} |"
                    )
                else:
                    lines.append(
                        f"| {scenario} | {labels[split]} | {family} | {best['config']} | "
                        f"{best['mean_total_tardiness']:.2f} | {best['mean_escaped_per_mix']:.2f} | {best['mean_inspections']:.2f} |"
                    )
    known = analysis["known_schedule_checks"]
    lines.extend(
        [
            "",
            "## Known schedule replay (development mix, independent scenario)",
            "",
            "| Schedule | Feasible | Tardiness | Inspections | Caught | Escaped | Latent |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for name, record in known["schedules"].items():
        lines.append(
            f"| {name} | {record['feasible']} | {record['total_tardiness']:.0f} | {record['inspections']} | "
            f"{record['caught']} | {record['escaped']} | {record['latent_defects']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic pinned two-machine permutation flow shop with a separate all-or-none batch-defect sensitivity layer; no public job-shop benchmark or measured defect/rework records were downloaded. Processing times and due dates do not depend on latent faults, and every policy shares identical latent faults per mix and scenario. No real quality-effect or factory performance claim follows.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    rows = run_all()
    analysis = summarize(rows)
    instance_payload = collect_instance_payload()
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "instance.json", instance_payload)
    write_json(out_dir / "schedule-results.json", rows)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("manufacturing_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "manufacturing-manifest/v1",
            "created_by": "manufacturing_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="manufacturing-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "instance.json", "schedule-results.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 5,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
