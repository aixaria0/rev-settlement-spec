# Rholo #762 amount API witness

Pinned Rholo source: `3ef439a1e959a06629072555b2544f4e6cf74815`. This overlay is applied only to a disposable GitHub Actions checkout. It compares ordinary amount replies on valid issuer-created payments and tests the public amount-math identity using a value created by `make(brand, empty)`.

| Kit | New purse reply | Issuer amount reply | Identity |
| --- | --- | --- | --- |
| Nat | `(true, 0)` | `(true, 7)` | both orders |
| Set | `(true, (brand, Set()))` | `(true, (brand, Set("alpha")))` | both orders |
| CopyBag | `(true, (brand, {}))` | `(true, (brand, {"alpha": 2}))` | both orders |

The expected interface is not a recommendation to change it. No new public `makeEmpty` is assumed. This tests the existing architecture's observable behavior, not equivalence to a refactored one. The choice between shared internal kind switches and per-kind operations is a design decision. No production, consensus, network, migration, or payment-authentication conclusion follows.
