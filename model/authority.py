"""Finite authority-policy model. Abstract tokens are not real Rholang names.

The external actor knows public bytes, public signing identity and URN, and
can possess an unrelated private name. A capability is bearer authority;
the holder label is provenance in this model, never a runtime identity check.
"""
from collections import deque
from dataclasses import dataclass, replace
import json

PUBLIC = ("bytes", "identity", "urn", "other_name")
OPS = ("redeem", "mint", "general_vault")
MUTANTS = ("bytes_as_name", "identity_as_authority", "urn_as_authority",
           "unrelated_name", "public_bootstrap", "public_facet_leak",
           "unrestricted_operation")

@dataclass(frozen=True)
class State:
    sealed: bool = False
    issuer_has: bool = False
    external_has: bool = False

def credentials(s, actor):
    has = s.issuer_has if actor == "issuer" else s.external_has
    return PUBLIC + (("redemption_name",) if has else ())

def accepts(s, actor, credential, op, mutant=None):
    if not s.sealed or credential not in credentials(s, actor):
        return False
    exact = credential == "redemption_name"
    if mutant == "bytes_as_name": exact |= credential == "bytes"
    if mutant == "identity_as_authority": exact |= credential == "identity"
    if mutant == "urn_as_authority": exact |= credential == "urn"
    if mutant == "unrelated_name": exact |= credential == "other_name"
    return exact and (op == "redeem" or mutant == "unrestricted_operation")

def transitions(s, mutant=None):
    # This transition represents a trusted internal install, not a public call.
    if not s.sealed:
        yield "trusted_install", State(True, True, False)
    if s.sealed:
        # Abstract read-only observations/restarts; real recovery is not modeled.
        yield "public_observation", s
        if mutant == "public_bootstrap":
            yield "public_reacquire", replace(s, external_has=True)
        if mutant == "public_facet_leak" and s.issuer_has:
            yield "public_facet_leaks_name", replace(s, external_has=True)
    # Public identities/bytes and ordinary fresh names never grant the token.

def explore(mutant=None):
    queue = deque([(State(), [])])
    seen = {State()}
    edges = 0
    queries = 0
    while queue:
        s, trace = queue.popleft()
        if s.external_has:
            return {"result":"COUNTEREXAMPLE", "property":"confinement",
                    "trace":trace, "state":s.__dict__}
        for actor in ("issuer", "external"):
            for c in credentials(s, actor):
                for op in OPS:
                    queries += 1
                    ok = accepts(s, actor, c, op, mutant)
                    expected = s.sealed and actor == "issuer" and c == "redemption_name" and op == "redeem"
                    if ok != expected:
                        return {"result":"COUNTEREXAMPLE", "property":"policy",
                                "trace":trace+[f"{actor}:{c}:{op}"],
                                "accepted":ok, "expected":expected}
        for label, t in transitions(s, mutant):
            edges += 1
            if t not in seen:
                seen.add(t)
                queue.append((t, trace+[label]))
    return {"result":"PASS_BOUNDED", "states":len(seen), "edges":edges,
            "authorization_queries":queries}

def main():
    data = {"scope":"symbolic bearer-policy model; not runtime security proof",
            "reference":explore(), "mutants":{m:explore(m) for m in MUTANTS}}
    print(json.dumps(data, indent=2, sort_keys=True))
    if data["reference"]["result"] != "PASS_BOUNDED" or any(
            r["result"] != "COUNTEREXAMPLE" for r in data["mutants"].values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
