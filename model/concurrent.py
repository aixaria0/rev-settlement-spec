"""Bounded interleaving model, not a distributed merge or actual runtime proof."""
from collections import deque
from dataclasses import dataclass, replace, asdict
import json

# Two purses, two external wallets, one fixed payment, two bound redemption IDs.
TOTAL = 3
INTENTS = ((0, 0, 1), (1, 1, 1))  # source purse, destination vault, amount
MUTANTS = ("double_deposit", "resurrect_payment", "duplicate_payout",
           "wrong_destination", "wrong_source", "unknown_compensation", "paid_compensation")

@dataclass(frozen=True)
class State:
    r: int = TOTAL
    purses: tuple = (2, 1)
    wallets: tuple = (0, 0)
    payment: str = "fresh"
    deposits: int = 0
    deposit_to: int = -1
    phases: tuple = ("unused", "unused")
    payouts: tuple = (0, 0)
    refusals: tuple = (0, 0)
    refunds: tuple = (0, 0)

def put(t, i, v):
    return t[:i] + (v,) + t[i+1:]

def add(t, i, a):
    return put(t, i, t[i]+a)

def pending(x):
    # Definitively refused but not yet restored remains an economic liability.
    return sum(a for (_, _, a), p in zip(INTENTS, x.phases)
               if p in ("pending", "refused"))

def violations(x):
    bad = []
    if min((x.r,) + x.purses + x.wallets) < 0:
        bad.append("nonnegative")
    if x.r + sum(x.wallets) != TOTAL:
        bad.append("native_conservation")
    if x.r != sum(x.purses) + (x.payment == "live") + pending(x):
        bad.append("backing")
    if x.deposits != int(x.payment == "spent") or x.deposit_to not in (
            (0, 1) if x.payment == "spent" else (-1,)):
        bad.append("payment_uniqueness")
    expected_purses = (2, 1)
    if x.payment != "fresh":
        expected_purses = add(expected_purses, 0, -1)
    if x.deposit_to in (0, 1):
        expected_purses = add(expected_purses, x.deposit_to, x.deposits)
    expected_wallets = (0, 0)
    for i, (src, dst, a) in enumerate(INTENTS):
        p = x.phases[i]
        if x.payouts[i] != int(p in ("paid", "confirmed")):
            bad.append("payout_uniqueness")
        if x.refusals[i] != int(p in ("refused", "restored")):
            bad.append("definitive_refusal")
        if x.refunds[i] != int(p == "restored"):
            bad.append("restoration_uniqueness")
        if x.payouts[i] + x.refunds[i] > 1:
            bad.append("exclusive_terminal_effect")
        expected_wallets = add(expected_wallets, dst, a*x.payouts[i])
        expected_purses = add(expected_purses, src, -a*int(p != "unused") + a*x.refunds[i])
    if x.purses != expected_purses:
        bad.append("purse_binding")
    if x.wallets != expected_wallets:
        bad.append("destination_binding")
    return sorted(set(bad))

def transitions(x, mutant=None):
    if x.payment == "fresh" and x.purses[0] >= 1:
        yield "withdraw:0", replace(x, purses=add(x.purses,0,-1), payment="live")
    if x.payment == "live":
        yield "deposit_refusal", x
        for dst in (0, 1):
            yield f"deposit:{dst}", replace(x, purses=add(x.purses,dst,1),
                     payment="spent", deposits=x.deposits+1, deposit_to=dst)
    if x.payment == "spent":
        # Concurrent losing deposit and retry have no committed effect.
        yield "deposit_retry_or_loser", x
        if mutant == "double_deposit":
            yield "double_deposit", replace(x, purses=add(x.purses,1,1),
                                             deposits=x.deposits+1)
        if mutant == "resurrect_payment" and x.purses[x.deposit_to] >= 1:
            # Preserve backing while reviving a consumed right: must fail uniqueness.
            yield "resurrect_payment", replace(x, payment="live",
                    purses=add(x.purses,x.deposit_to,-1))
    for i, (src, dst, a) in enumerate(INTENTS):
        p = x.phases[i]
        if p == "unused" and x.purses[src] >= a:
            yield f"reserve:{i}", replace(x, purses=add(x.purses,src,-a),
                                           phases=put(x.phases,i,"pending"))
            if mutant == "wrong_source" and x.purses[1-src] >= a:
                yield f"wrong_source:{i}", replace(x,purses=add(x.purses,1-src,-a),
                                                    phases=put(x.phases,i,"pending"))
        if p != "unused":
            # Reused ID, including mismatched payload, cannot change state.
            yield f"retry:{i}", x
            yield f"conflicting_payload:{i}", x
        if p == "pending":
            if x.r >= a:
                yield f"settle:{i}", replace(x,r=x.r-a,wallets=add(x.wallets,dst,a),
                        phases=put(x.phases,i,"paid"),payouts=add(x.payouts,i,1))
                if mutant == "wrong_destination":
                    yield f"wrong_destination:{i}", replace(x,r=x.r-a,
                        wallets=add(x.wallets,1-dst,a),phases=put(x.phases,i,"paid"),
                        payouts=add(x.payouts,i,1))
            yield f"definitive_refusal:{i}", replace(x,phases=put(x.phases,i,"refused"),
                                                       refusals=add(x.refusals,i,1))
        if p in ("pending","paid","refused"):
            yield f"reply_unknown:{i}", x
        if p == "paid":
            yield f"confirm:{i}", replace(x,phases=put(x.phases,i,"confirmed"))
            if mutant == "duplicate_payout" and x.r >= a:
                yield f"duplicate_payout:{i}", replace(x,r=x.r-a,
                    wallets=add(x.wallets,dst,a),payouts=add(x.payouts,i,1))
        if p == "refused" or (mutant == "unknown_compensation" and p == "pending") or (
                mutant == "paid_compensation" and p == "paid"):
            label = "restore" if p == "refused" else mutant
            yield f"{label}:{i}", replace(x,purses=add(x.purses,src,a),
                 phases=put(x.phases,i,"restored"),refunds=add(x.refunds,i,1))

def roundtrip(x):
    # Ideal durable snapshot; tests representation only, not storage crash atomicity.
    data=json.loads(json.dumps(asdict(x),sort_keys=True))
    for k in ("purses","wallets","phases","payouts","refusals","refunds"):
        data[k]=tuple(data[k])
    return State(**data)

def explore(mutant=None):
    start=State()
    seen={start}
    q=deque([(start,[])])
    edges=0
    observed=set()
    while q:
        x, trace=q.popleft()
        bad=violations(x)
        if bad:
            return {"result":"COUNTEREXAMPLE","trace":trace,"violations":bad,
                    "state":asdict(x)}
        if roundtrip(x) != x:
            return {"result":"COUNTEREXAMPLE","trace":trace,"violations":["snapshot"]}
        for label,y in transitions(x,mutant):
            edges+=1
            observed.add(label)
            if y not in seen:
                seen.add(y)
                q.append((y,trace+[label]))
    return {"result":"PASS_BOUNDED","states":len(seen),"edges":edges,
            "snapshot_roundtrips":len(seen),"observed_actions":sorted(observed)}

def main():
    result={"bounds":{"purses":2,"wallets":2,"payment_ids":1,
                      "redemption_ids":2,"initial_reserve":TOTAL,"intents":INTENTS},
            "reference":explore(),"mutants":{m:explore(m) for m in MUTANTS}}
    print(json.dumps(result,indent=2,sort_keys=True))
    if result["reference"]["result"] != "PASS_BOUNDED" or any(
            r["result"] != "COUNTEREXAMPLE" for r in result["mutants"].values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
