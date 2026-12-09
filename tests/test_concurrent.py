import unittest
from model.concurrent import State, transitions, explore, MUTANTS, violations, roundtrip

def run(*labels):
    x=State()
    for label in labels:
        x=dict(transitions(x))[label]
        if violations(x):
            raise AssertionError(violations(x))
    return x

class ConcurrentTests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(explore()["result"], "PASS_BOUNDED")

    def test_mutants(self):
        for m in MUTANTS:
            with self.subTest(mutant=m):
                self.assertEqual(explore(m)["result"], "COUNTEREXAMPLE")

    def test_two_deposit_orders(self):
        for dst in (0,1):
            x=run("withdraw:0",f"deposit:{dst}")
            self.assertEqual(x.deposits,1)
            self.assertEqual(x.deposit_to,dst)
            self.assertEqual(dict(transitions(x))["deposit_retry_or_loser"],x)
            self.assertNotIn(f"deposit:{1-dst}",dict(transitions(x)))

    def test_refused_deposit_preserves_live_right(self):
        x=run("withdraw:0","deposit_refusal")
        self.assertEqual(x.payment,"live")
        self.assertEqual(x.deposits,0)
        self.assertIn("deposit:1",dict(transitions(x)))

    def test_lost_reply_after_payout(self):
        x=run("reserve:0","settle:0","reply_unknown:0")
        x=roundtrip(x)
        self.assertEqual(dict(transitions(x))["retry:0"],x)
        self.assertEqual(dict(transitions(x))["conflicting_payload:0"],x)
        self.assertNotIn("restore:0",dict(transitions(x)))
        self.assertNotIn("settle:0",dict(transitions(x)))
        self.assertEqual(dict(transitions(x))["confirm:0"].payouts[0],1)

    def test_refusal_restores_once(self):
        x=run("reserve:1","definitive_refusal:1","reply_unknown:1","restore:1")
        self.assertEqual(x.purses,(2,1))
        self.assertNotIn("restore:1",dict(transitions(x)))
        self.assertNotIn("settle:1",dict(transitions(x)))

    def test_two_operations_interleave(self):
        x=run("reserve:0","reserve:1","settle:1","definitive_refusal:0",
              "restore:0","confirm:1")
        self.assertEqual(x.r,2)
        self.assertEqual(x.wallets,(0,1))
