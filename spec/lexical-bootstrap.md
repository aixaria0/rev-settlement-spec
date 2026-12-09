# Lexical bootstrap candidate — v0.9

## Scope

An isolated synthetic Nat issuer installation, not actual Casper genesis
or a native reserve grant. The earlier source spike established broad
environment capture in the normalizer. This variant needs no additional
environment bindings and introduces no global URN or native handler.

The reviewed v0.8 issuer is transformed by a deterministic, anchored generator.
The generated artifact is checked in CI. A private one-shot mint receive is
used by a lexical initialization continuation. It creates synthetic supply
10 in an internal purse; the public output publishes only the issuer facet
after the initialization reply. The initial purse is deliberately not
exported and its balance is not available to the public client. This is
a fixture for capability lifecycle, not useful REV issuance.

The public issuer explicitly refuses the synthetic mint verb. The fixture's
host-local gate requires exact artifact equality, at most one admitted
attempt, successful evaluation and a readiness witness. It is not a chain
authorization mechanism, cryptographic attestation, or durable install flag.
Ordinary code could install its own unrelated contract. Public fixture
channels are not trusted registry aliases.

## Acceptance probes

- Exact-artifact and duplicate rejection at the fixture boundary; one
  readiness witness and issuer output.
- Replay of the same artifact/seed from the same empty base, comparing
  event consumption and resulting checkpoint root.
- Checkpoint/reset then ordinary synthetic issuer use with explicit
  mint refusal, unchanged supply, and zero new purse balance.

No real reserve credentials, external network, or mainnet/testnet operations.
The tests exercise behavior at the chosen interface; they do not establish
global noninterference, opaque-state confidentiality, admission soundness,
or confinement against arbitrary reflective terms.

## Required further qualification

Actual Casper genesis play/replay integration, durable artifact identity and
trusted installation boundary; proving safe native-to-Rholang capability
delivery without broad capture; exact reserve-only authority and issuer
authorization/refinement. Distributed merge/recovery and storage faults are
also open. This lexical experiment is a useful narrower alternative for
initialization, not a replacement for those obligations.
