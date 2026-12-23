import json
import tempfile
import unittest
from pathlib import Path

from manufacturing_study import study
from manufacturing_study.core import FAMILIES, MIXES, SCENARIOS, TARDINESS_BUDGET, policy_configs


class ManufacturingStudyTests(unittest.TestCase):
    def test_protocol_declares_separated_layers_and_budget(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["pinned_instance"]["mixes"], MIXES)
        self.assertEqual(protocol["pinned_instance"]["development_mix"], 0)
        self.assertEqual(protocol["pinned_instance"]["held_out_mixes"], [1, 2, 3])
        self.assertEqual(set(protocol["defect_process"]["scenarios"]), set(SCENARIOS))
        self.assertTrue(protocol["defect_process"]["separate_layer"])
        self.assertEqual(protocol["matched_tardiness_budget"]["mean_total_tardiness_per_mix"], TARDINESS_BUDGET)
        self.assertEqual(set(protocol["policies"]), set(FAMILIES))
        self.assertIn("synthetic", " ".join(protocol["limitations"]).lower())
        self.assertIn("No remote", protocol["release_boundary"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            instance_payload = json.loads((target / "instance.json").read_text())
            rows = json.loads((target / "schedule-results.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["all_schedules_feasible"])
            self.assertTrue(gate["matched_latent_faults_across_policies"])
            self.assertTrue(gate["two_feasible_schedules_replayed"])
            self.assertTrue(gate["within_budget_candidates_exist"])
            self.assertTrue(gate["correlated_defect_sensitivity_present"])
            self.assertEqual(
                gate["rows"],
                MIXES * len(SCENARIOS) * len(policy_configs()),
            )
            self.assertEqual(len(rows), gate["rows"])
            self.assertEqual(len(instance_payload["instances"]), MIXES)
            self.assertIn("fault_certificate_sha256", instance_payload["certificate"])
            self.assertEqual(set(analysis["by_scenario"]), set(SCENARIOS))
            for scenario in SCENARIOS:
                family_data = analysis["by_scenario"][scenario]["matched_budget"]["held_out"]["families"]
                self.assertEqual(set(family_data), set(FAMILIES))
                self.assertIsNotNone(family_data["rolling_risk_aware"]["within_budget_best"])
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
