#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
pin=c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
src="${1:?provide a disposable pinned Rholo checkout}"
cd "$src"
test "$(git rev-parse HEAD)" = "$pin"
test -z "$(git status --porcelain)"
python3 - "$root/evidence/runtime-v0.5/source.json" "$root/evidence/runtime-v0.6/source.json" "$root/evidence/tcb-v0.12/static.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
for manifest in sys.argv[1:]:
    m=json.load(open(manifest))
    for p,h in m.get("sha256",m.get("source_hashes",{})).items():
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h, p
print("Pinned source hashes verified")
PY
test ! -e rholang/tests/rev_genesis_probe.rs
test ! -e rholang/tests/rev_refinement_probe.rs
test ! -e rholang/tests/rev_prototype_probe.rs
test ! -e rholang/tests/rev_prototype
test ! -e rholang/tests/rev_bootstrap_probe.rs
test ! -e rholang/tests/rev_bootstrap
test ! -e rholang/tests/rev_issuer_refinement_probe.rs
test ! -e rholang/tests/rev_issuer_refinement
test ! -e rholang/tests/rev_comparison_probe.rs
test ! -e rholang/tests/rev_comparison
python3 "$root/runtime/build_bootstrap.py" --check
trap 'rm -f rholang/tests/rev_genesis_probe.rs rholang/tests/rev_refinement_probe.rs rholang/tests/rev_prototype_probe.rs rholang/tests/rev_bootstrap_probe.rs rholang/tests/rev_issuer_refinement_probe.rs rholang/tests/rev_comparison_probe.rs; rm -rf rholang/tests/rev_prototype rholang/tests/rev_bootstrap rholang/tests/rev_issuer_refinement rholang/tests/rev_comparison' EXIT
cp "$root/runtime/rev_genesis_probe.rs" rholang/tests/rev_genesis_probe.rs
cp "$root/runtime/rev_refinement_probe.rs" rholang/tests/rev_refinement_probe.rs
cp "$root/runtime/rev_prototype_probe.rs" rholang/tests/rev_prototype_probe.rs
cp -r "$root/runtime/prototype" rholang/tests/rev_prototype
cp "$root/runtime/rev_bootstrap_probe.rs" rholang/tests/rev_bootstrap_probe.rs
cp -r "$root/runtime/bootstrap" rholang/tests/rev_bootstrap
cp "$root/runtime/rev_issuer_refinement_probe.rs" rholang/tests/rev_issuer_refinement_probe.rs
cp -r "$root/runtime/issuer_refinement" rholang/tests/rev_issuer_refinement
cp "$root/runtime/rev_comparison_probe.rs" rholang/tests/rev_comparison_probe.rs
cp -r "$root/runtime/comparison" rholang/tests/rev_comparison
cargo test --locked -p rchain-rholang --test rev_genesis_probe --test rev_refinement_probe --test rev_prototype_probe --test rev_bootstrap_probe --test rev_issuer_refinement_probe --test rev_comparison_probe -- --nocapture
