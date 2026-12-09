# Quantitative TCB evidence — v0.12

- Measured commit: f00f7a1e692bb691e3f7ef5bebc2032d22f0b3ce.
- Upstream Rholo pin: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
- [Runtime CI](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678), job 148009053805; 21 passed, zero failed or ignored.
- [Model CI](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515708): all three jobs passed.
- [Artifact](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48217515678/artifacts/16243643847).
- Artifact ZIP SHA-256: db7df3ec10a2beb24bd315cb17cec673c51f9dcf83db646658c9e547c2168f4b, verified before extraction.
- One warm-up pair and seven measured pairs on the same Ubuntu CI runner, alternating backend order. All observable traces matched.
- The CI summary was reproduced from the downloaded raw log and checked for exact equality; derived.json is independently reproducible with derive.py.

Reproduce from repository root:

    (cd evidence/tcb-v0.12 && sha256sum -c SHA256SUMS)
    gzip -dc evidence/tcb-v0.12/probe.log.gz > /tmp/rev-tcb.log
    python3 runtime/metrics/summarize.py /tmp/rev-tcb.log /tmp/rev-tcb.json
    diff -u evidence/tcb-v0.12/summary.json /tmp/rev-tcb.json
    python3 evidence/tcb-v0.12/derive.py | diff -u evidence/tcb-v0.12/derived.json -

The raw log, original CI summary, supplementary metrics, pinned source
inventory and measurement source hashes are retained. The results concern
the synthetic Nat comparison only, not the production REV reserve design.
