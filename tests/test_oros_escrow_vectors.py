"""Verify arithmetic and discriminating power of reference vectors, not interoperability."""
import copy
import json
from pathlib import Path
import unittest

FIXTURES = Path(__file__).resolve().parents[1] / "spec" / "oros-escrow-vectors.json"
BUCKETS = ("alice", "bob", "escrow", "live")
ZERO = [0, 0]
START_ALICE = [10, 0]
START_BOB = [0, 3]
START_SUPPLY = [10, 3]


def add(a, b):
    return [a[0] + b[0], a[1] + b[1]]


def subtract(a, b):
    return [a[0] - b[0], a[1] - b[1]]


def expected(case_id):
    offer_a = [7, 0]
    swap = case_id == "swap"
    offer_b = [0, 2] if swap else ZERO
    a_remaining, b_remaining = subtract(START_ALICE, offer_a), subtract(START_BOB, offer_b)
    offers = add(offer_a, offer_b)

    def checkpoint(name, a, b, e=ZERO, live=ZERO):
        return dict(id=name, alice=a, bob=b, escrow=e, live=live)

    return {
        "id": case_id,
        "expected_outcome": "fulfilled" if swap else "offer_rejected",
        "offers": {"alice": offer_a, "bob": offer_b if swap else None},
        "refund": ZERO if swap else offer_a,
        "checkpoints": [
            checkpoint("ready", START_ALICE, START_BOB),
            checkpoint("offers_withdrawn", a_remaining, b_remaining, live=offers),
            checkpoint("accepted_offers_in_escrow", a_remaining, b_remaining, e=offers),
            checkpoint("terminal", add(a_remaining, offer_b), add(b_remaining, offer_a))
            if swap else checkpoint("terminal", START_ALICE, START_BOB),
        ],
    }


def conserved(checkpoint):
    values = [checkpoint[bucket] for bucket in BUCKETS]
    return all(
        len(v) == 2 and all(type(n) is int and n >= 0 for n in v) for v in values
    ) and [sum(v[i] for v in values) for i in range(2)] == START_SUPPLY


class OrosReferenceTests(unittest.TestCase):
    def setUp(self):
        self.fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))

    def test_reference_metadata_and_exact_census(self):
        f = self.fixtures
        self.assertEqual(f["schema_version"], 1)
        self.assertEqual(f["status"], "REFERENCE_ONLY_NOT_EXECUTED")
        self.assertEqual(f["source_sha"], "896d87cd0ba4b38e158113efdba2dedb40378604")
        self.assertEqual(f["brands"], ["BUCKS", "SHARES"])
        self.assertEqual(f["issued"], START_SUPPLY)
        self.assertEqual([case["id"] for case in f["cases"]],
                         ["swap", "refund_on_counterparty_rejection"])

    def test_checkpoints_and_per_brand_conservation(self):
        for case in self.fixtures["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(case, expected(case["id"]))
                for cut in case["checkpoints"]:
                    self.assertTrue(conserved(cut), cut["id"])

    def test_conserved_value_in_wrong_purse_is_not_success(self):
        case = copy.deepcopy(expected("swap"))
        terminal = case["checkpoints"][-1]
        terminal["alice"], terminal["bob"] = terminal["bob"], terminal["alice"]
        self.assertTrue(conserved(terminal))
        self.assertNotEqual(case, expected("swap"))

    def test_unfinished_refund_and_duplicate_claims_are_distinguished(self):
        case = copy.deepcopy(expected("refund_on_counterparty_rejection"))
        terminal = case["checkpoints"][-1]
        terminal["alice"], terminal["escrow"] = [3, 0], [7, 0]
        self.assertTrue(conserved(terminal))
        self.assertNotEqual(case, expected(case["id"]))
        terminal["live"] = [7, 0]
        self.assertFalse(conserved(terminal))
