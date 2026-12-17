# Oros independent-issuer experiment: acceptance contract

**Status: reference fixtures only.** No Rholo–Oros exchange or OCapN transport run is claimed. This does not qualify Rholo #762, alter its merge criteria, or settle the old-token compatibility decision.

## Inputs and prior evidence

- Oros: [`value-games@896d87cd`, escrow implementation](https://github.com/Oros-AI/value-games/blob/896d87cd0ba4b38e158113efdba2dedb40378604/packages/ertp-books/src/escrow-ertp.ts#L41-L139) and [existing swap and rejected-offer tests](https://github.com/Oros-AI/value-games/blob/896d87cd0ba4b38e158113efdba2dedb40378604/packages/ertp-books/test/escrow-ertp.test.ts#L24-L167). The tests are local and assert terminal balances; the stage vectors here are specified expectations, not captured observations.
- Rholo implementation candidate for inspection: [`8a4b8496`](https://github.com/rhovision-org/rholo/commit/8a4b8496da7db66340e5692db1aae21d7e5a6744); eventual execution must pin the actual checkout, image and genesis. Native-token baseline: [`bf6a71ff`](https://github.com/rhovision-org/rholo/blob/bf6a71fff5d2db5fa389308ad95b0922cc74b457/casper/src/genesis/resources/ERTP.rho#L195-L204).
- The [earlier mixed trial](https://github.com/rhovision-org/rholo/issues/758#issuecomment-7640284351) used an adapted shop, in-memory CapTP and local SQLite. The [ICP widget shop](https://github.com/Oros-AI/value-games/issues/5#issuecomment-7078245708) is a different reference scenario. Neither is an execution of the mixed escrow defined here.

## Client boundary

Freeze the Oros escrow logic. Run the same cases with (A) Rholo issuing BUCKS and an independently maintained Oros backend issuing SHARES, and (B) the assignments reversed. Label Oros-only reference, production Rholo and mixed live-transport results separately. Use synthetic assets, isolated nodes and no public network writes.

| Consumer operation | Boundary to verify |
|---|---|
| `makeEmptyPurse` | The inspected Oros client calls this synchronously. A remote bridge must state how it supplies a purse; a change to exchange control flow is not an unchanged-client result. |
| `deposit` | Oros expects a branded `{brand, value}` and a rejected outcome on failure; [Rholo Nat returns a tagged result with a bare balance on success](https://github.com/rhovision-org/rholo/blob/8a4b8496da7db66340e5692db1aae21d7e5a6744/casper/src/genesis/resources/ERTP.rho#L450-L471). A new purse's deposit amount and its balance after multiple deposits are different semantic facts. Do not relabel one as the other. An agreed bridge must recover the deposited amount through authorized observations, specify its handling of intervening updates, and retain original results separately. If the interface cannot preserve that contract, mark the arm unsupported. |
| `withdraw` / deposit facet `receive` | Verify the typed amount, brand, payout destination and consumed payment from issuer-owned observations. Adapters must not implement exchange, refund or settlement logic, supply additional authority, or turn a refusal or unclear response into success. |
| Legacy raw REV token | The inspected Oros escrow does not call it. The old accessor returned a native holding name; the [candidate returns a payment identity](https://github.com/rhovision-org/rholo/blob/8a4b8496da7db66340e5692db1aae21d7e5a6744/casper/src/genesis/resources/ERTP.rho#L1296-L1310). Direct public bearer split/redeem does not preserve that contract. Require a real caller and separate acceptance case if Dan says the legacy path is required. |

## Reference oracle

The machine-readable fixture is [oros-escrow-vectors.json](oros-escrow-vectors.json). Initial issued totals are 10 BUCKS and 3 SHARES. For each brand, at a specified checkpoint sum Alice's and Bob's available purse balances, escrow purse balances, and distinct in-flight live payment amounts not already counted in a purse. Exclude spent payments and any backing entry representing the same claim. The two brands are checked separately; one brand cannot make up for a shortage in the other. No mint or burn is allowed after provisioning.

Use the tuple (Alice BUCKS, Bob BUCKS, Alice SHARES, Bob SHARES). The fulfilled swap is (10,0,0,3) -> (3,7,2,1). In the rejected-offer case, Alice offers 7 BUCKS and Bob's offer rejects before any SHARES withdrawal; the terminal tuple remains (10,0,0,3). Require one fully returned 7-BUCKS claim from an accepted deposit, not necessarily the original payment identity. An unresolved withdrawal or escrow claim, a wrong recipient, or a failure normalized into success is not a pass. Stage vectors are chosen cuts; allowable asynchronous intermediate schedules need not match across implementations.

For a future hosted run: pin actual checkout/build/image/genesis, client and adapter hashes, job/run/attempt and transport; collect tagged replies plus independent, pinned state reads from the issuing backends. For unsupported transport, missing evidence or failed checks, record the individual arm accordingly. No mixed-issuer success, cross-ledger atomicity, conflict reconciliation, live-network behavior, or native-token compatibility is inferred from these fixtures or their Python checks.

## Decision requested

Does Oros require a direct native REV token caller, or is the public capability path the supported boundary? Is the independent exchange required before closing #758 or a separately owned follow-up? These decisions do not waive the separately reported branch-merge accounting failure.
