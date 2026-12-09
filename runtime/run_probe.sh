#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
pin=c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e
src="${1:?provide a disposable pinned Rholo checkout}"
cd "$src"
test "$(git rev-parse HEAD)" = "$pin"
test -z "$(git status --porcelain)"
python3 - "$root/evidence/runtime-v0.5/source.json" "$root/evidence/runtime-v0.6/source.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
for manifest in sys.argv[1:]:
    m=json.load(open(manifest))
    for p,h in m["sha256"].items():
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h, p
print("Pinned source hashes verified")
PY
test ! -e rholang/tests/rev_genesis_probe.rs
test ! -e rholang/tests/rev_refinement_probe.rs
trap 'rm -f rholang/tests/rev_genesis_probe.rs rholang/tests/rev_refinement_probe.rs' EXIT
cp "$root/runtime/rev_genesis_probe.rs" rholang/tests/rev_genesis_probe.rs
cp "$root/runtime/rev_refinement_probe.rs" rholang/tests/rev_refinement_probe.rs
cargo test --locked -p rchain-rholang --test rev_genesis_probe --test rev_refinement_probe -- --nocapture
