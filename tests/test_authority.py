import unittest
from model.authority import State, accepts, explore, MUTANTS, OPS

class AuthorityTests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(explore()["result"], "PASS_BOUNDED")

    def test_negative_controls(self):
        for mutant in MUTANTS:
            with self.subTest(mutant=mutant):
                self.assertEqual(explore(mutant)["result"], "COUNTEREXAMPLE")

    def test_token_is_bearer_not_identity(self):
        # Deliberately unreachable leaked-capability state: possession authorizes.
        self.assertTrue(accepts(State(True, True, True), "external",
                                "redemption_name", "redeem"))

    def test_before_install(self):
        self.assertFalse(accepts(State(), "issuer", "redemption_name", "redeem"))

    def test_attenuation(self):
        s = State(True, True, False)
        for op in OPS:
            self.assertEqual(accepts(s, "issuer", "redemption_name", op),
                             op == "redeem")
