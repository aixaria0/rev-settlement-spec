import unittest
from model.checker import State, transitions, explore, valid

class SettlementTests(unittest.TestCase):
    def test_reference_exhaustive(self):
        self.assertEqual(explore()["result"], "PASS_BOUNDED")

    def test_mutations(self):
        for mutant in ("duplicate_credit", "payout_first", "false_compensation"):
            with self.subTest(mutant=mutant):
                self.assertEqual(explore(mutant)["result"], "COUNTEREXAMPLE")

    def test_terminal_operations_cannot_repeat(self):
        x=State()
        for label in ("fund:0","credit:0","reserve:0","pay:0"):
            x=dict(transitions(x))[label]
            self.assertTrue(valid(x))
        self.assertNotIn("pay:0",dict(transitions(x)))
        self.assertNotIn("credit:0",dict(transitions(x)))
        self.assertNotIn("refuse:0",dict(transitions(x)))

    def test_refusal_is_terminal(self):
        x=State()
        for label in ("fund:0","credit:0","reserve:0","refuse:0"):
            x=dict(transitions(x))[label]
        self.assertTrue(valid(x))
        self.assertEqual(x.s,1)
        self.assertNotIn("pay:0",dict(transitions(x)))
