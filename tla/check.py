"""Run pinned TLC and require real invariant failures for each mutant.

No state constraints or depth limits. A timeout, parse error, unexpected
invariant or any other nonzero exit is a harness failure, never a witness.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CASES = {
    "reference": None,
    "stale_reserve": {"Nonnegative"},
    "duplicate_native": {"OutcomeAccounting", "Backing"},
    "wrong_destination": {"Binding"},
    "unknown_restore": {"OutcomeAccounting", "Backing"},
    "forget_outcome": {"OutcomeAccounting", "Backing"},
}
INVARIANTS = ("TypeOK", "Nonnegative", "Backing", "NativeConservation",
              "OutcomeAccounting", "Binding", "ReplyAuthentic", "OfflineVolatile")

def check(jar, output):
    expected_hash = (ROOT / "tla2tools.sha256").read_text().split()[0]
    actual_hash = hashlib.sha256(jar.read_bytes()).hexdigest()
    if actual_hash != expected_hash:
        raise RuntimeError("TLC SHA-256 mismatch")
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for mode, allowed in CASES.items():
        with tempfile.TemporaryDirectory(prefix="rev-tlc-") as tmp:
            wd = Path(tmp)
            (wd / "SettlementRecovery.tla").write_bytes((ROOT / "SettlementRecovery.tla").read_bytes())
            config = ('CONSTANT Mode = "' + mode + '"\nSPECIFICATION Spec\n'
                      + 'CHECK_DEADLOCK FALSE\n'
                      + '\n'.join('INVARIANT ' + inv for inv in INVARIANTS) + '\n')
            (wd / "SettlementRecovery.cfg").write_text(config)
            p = subprocess.run(["java", "-XX:+UseParallelGC", "-Xmx512m", "-cp", str(jar),
                                "tlc2.TLC", "-workers", "1", "-fp", "0",
                                "-config", "SettlementRecovery.cfg", "SettlementRecovery.tla"],
                               cwd=wd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, timeout=90)
            log = p.stdout
            (output / (mode + ".log")).write_text(log)
            failed = re.search(r"Invariant (\w+) is violated", log)
            stats = re.findall(r"([\d,]+) states generated, ([\d,]+) distinct states found, ([\d,]+) states left on queue", log)
            counts = {}
            if stats:
                counts = dict(zip(("generated","distinct","queued"), (int(v.replace(",","")) for v in stats[-1])))
            if allowed is None:
                if p.returncode != 0 or "Model checking completed. No error has been found." not in log or not counts or counts["queued"] != 0:
                    raise RuntimeError(mode + " did not exhaust state space:\n" + log[-8000:])
                results[mode] = {"result":"PASS_BOUNDED", **counts}
            else:
                if p.returncode != 12 or not failed or failed.group(1) not in allowed or "State 2:" not in log:
                    raise RuntimeError(mode + " did not yield the required invariant witness:\n" + log[-8000:])
                results[mode] = {"result":"COUNTEREXAMPLE", "invariant":failed.group(1), **counts}
            print(mode, results[mode], flush=True)
    report = {"tlc_version":"1.7.4","jar_sha256":actual_hash,
              "scope":"finite single-purse competing redemptions, durable outcome and volatile reply",
              "results":results}
    (output / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--jar",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    check(args.jar.resolve(),args.output.resolve())
