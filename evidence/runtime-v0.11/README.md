# Native / Rholang Nat issuer comparison evidence
Probe commit: 24186c7bdd98518d798eb982ff607e525cec1858.
Upstream pin: c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e.
[CI run 48212312085](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48212312085), job 147991356287.
The 21 isolated runtime tests passed. One common workload on both Nat
implementations matched all four observations: initial, purchase, refund,
and checkpoint/reset. This is not an Oros execution or a REV reserve test.
The raw job log and source identity at the tested commit are retained.
