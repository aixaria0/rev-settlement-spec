import unittest
from experiment.compare import compare, workload, identity_checks
from experiment.materialized import Materialized
from experiment.journal import Journal

class IndependentExperimentTests(unittest.TestCase):
    def test_bounded_differential_campaign(self):
        r=compare()
        self.assertEqual(r["matched_cases"],990)
        self.assertEqual(r["matched_observation_points"],2970)
    def test_oros_reference(self):
        for backend in (Materialized,Journal):
            r=workload(backend,10,1,3,2,False)
            self.assertEqual(r["after_reopen"],[7,1,3,0])
            self.assertEqual([t["outcome"] for t in r["trace"]],["Bought","SoldOut"])
    def test_linear_rights(self):
        for backend in (Materialized,Journal):
            self.assertTrue(all(identity_checks(backend).values()))
