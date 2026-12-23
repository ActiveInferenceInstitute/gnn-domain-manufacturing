import copy
import unittest

from manufacturing_study.core import (
    BATCHES,
    JOBS_PER_MIX,
    MIXES,
    MU_GRID,
    PERIOD_GRID,
    SCENARIOS,
    make_instance,
    periodic_schedule,
    policy_configs,
    rolling_schedule,
    simulate_config,
    spt_order,
    validate_schedule,
)


class ManufacturingCoreTests(unittest.TestCase):
    def test_pinned_instance_layers_and_reproducibility(self):
        self.assertEqual(MIXES, 4)
        for mix in range(MIXES):
            first = make_instance(mix)
            second = make_instance(mix)
            self.assertEqual(first, second)
            self.assertEqual(first["split"], "development" if mix == 0 else "held_out")
            jobs = first["processing"]["jobs"]
            self.assertEqual(len(jobs), JOBS_PER_MIX)
            self.assertEqual(len({job["batch_id"] for job in jobs}), BATCHES)
            self.assertTrue(all(job["batch_id"].startswith(f"M{mix}-B") for job in jobs))
            self.assertTrue(all(job["p1"] >= 2 and job["p2"] >= 3 for job in jobs))
            self.assertEqual(set(first["defect_process"]["latent_defects"]), set(SCENARIOS))
            self.assertNotIn("latent_defects", first["processing"])
            for scenario in SCENARIOS:
                faults = first["defect_process"]["latent_defects"][scenario]
                self.assertEqual(len(faults), JOBS_PER_MIX)
                self.assertTrue(all(isinstance(value, bool) for value in faults))
        with self.assertRaises(ValueError):
            make_instance(MIXES)

    def test_validator_accepts_known_schedules_and_rejects_tampering(self):
        instance = make_instance(0)
        configs = {config["config"]: config for config in policy_configs()}
        spt_record = simulate_config(instance, "independent", configs["spt_dispatch"])
        periodic_record = simulate_config(instance, "independent", configs["periodic_k2"])
        self.assertTrue(spt_record["feasible"])
        self.assertTrue(periodic_record["feasible"])
        self.assertTrue(validate_schedule(instance, "independent", spt_record))
        self.assertTrue(validate_schedule(instance, "independent", periodic_record))
        tampered_order = copy.deepcopy(spt_record)
        tampered_order["order"] = list(reversed(tampered_order["order"]))
        self.assertFalse(validate_schedule(instance, "independent", tampered_order))
        tampered_inspection = copy.deepcopy(spt_record)
        tampered_inspection["inspected_jobs"] = [0]
        self.assertFalse(validate_schedule(instance, "independent", tampered_inspection))
        tampered_metric = copy.deepcopy(spt_record)
        tampered_metric["escaped"] = spt_record["escaped"] + 1
        self.assertFalse(validate_schedule(instance, "independent", tampered_metric))

    def test_spt_and_periodic_inspection_counts(self):
        instance = make_instance(1)
        order = spt_order(instance)
        self.assertEqual(sorted(order), list(range(JOBS_PER_MIX)))
        self.assertEqual(order, spt_order(instance))
        for period in PERIOD_GRID:
            order_p, inspected = periodic_schedule(instance, period)
            self.assertEqual(order_p, order)
            expected = len([pos for pos in range(JOBS_PER_MIX) if pos % period == 0])
            self.assertEqual(len(inspected), expected)
            self.assertTrue(set(inspected).issubset(set(order)))
        configs = {config["config"]: config for config in policy_configs()}
        spt = simulate_config(instance, "independent", configs["spt_dispatch"])
        self.assertEqual(spt["inspections"], 0)
        self.assertEqual(spt["caught"], 0)
        self.assertEqual(spt["escaped"], spt["latent_defects"])

    def test_rolling_policy_deterministic_and_risk_updates(self):
        instance = make_instance(0)
        faults = instance["defect_process"]["latent_defects"]["independent"]
        first = rolling_schedule(instance, faults, 0.05)
        second = rolling_schedule(instance, faults, 0.05)
        self.assertEqual(first, second)
        order, inspected = first
        self.assertEqual(sorted(order), list(range(JOBS_PER_MIX)))
        self.assertEqual(len(inspected), len(set(inspected)))
        self.assertTrue(set(inspected).issubset(set(order)))
        configs = {config["config"]: config for config in policy_configs()}
        m0 = simulate_config(instance, "independent", configs["rolling_mu_0.0"])
        self.assertEqual(m0["inspections"], JOBS_PER_MIX)
        self.assertEqual(m0["escaped"], 0)
        self.assertEqual(m0["caught"], m0["latent_defects"])
        self.assertIn(0.05, MU_GRID)

    def test_matched_faults_and_escaped_accounting(self):
        instance = make_instance(2)
        configs = policy_configs()
        for scenario in SCENARIOS:
            faults = instance["defect_process"]["latent_defects"][scenario]
            latent = sum(faults)
            for config in configs:
                record = simulate_config(instance, scenario, config)
                self.assertTrue(record["feasible"])
                self.assertEqual(record["latent_defects"], latent)
                self.assertEqual(record["caught"] + record["escaped"], latent)
                self.assertGreaterEqual(record["total_tardiness"], 0.0)
                self.assertEqual(len(record["completion_times"]), JOBS_PER_MIX)
                self.assertTrue(all(value >= 0.0 for value in record["completion_times"]))


if __name__ == "__main__":
    unittest.main()
