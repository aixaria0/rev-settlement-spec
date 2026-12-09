"""Finite exhaustive exploration with immutable per-operation state.

Two funding and two redemption intents, fixed positive amounts, one aggregate
purse, finite external wallet. No real capabilities or transport are modeled.
"""
from collections import deque
from dataclasses import dataclass, replace
import json

# phase 0=unused, 1=pending, 2=completed, 3=definitively refused
FUNDS = (1, 2)
REDEEMS = (1, 2)
TOTAL = 3

@dataclass(frozen=True)
class State:
    r: int = 0
    s: int = 0
    wallet: int = TOTAL
    fund: tuple = (0, 0)
    redeem: tuple = (0, 0)

def pending(phases, amounts):
    return sum(a for a, phase in zip(amounts, phases) if phase == 1)

def liabilities(x):
    return x.s + pending(x.fund, FUNDS) + pending(x.redeem, REDEEMS)

def valid(x):
    return (min(x.r, x.s, x.wallet) >= 0 and
            x.r + x.wallet == TOTAL and liabilities(x) == x.r)

def mark(phases, i, value):
    return phases[:i] + (value,) + phases[i+1:]

def transitions(x, mutant=None):
    for i, a in enumerate(FUNDS):
        phase = x.fund[i]
        if phase == 0 and x.wallet >= a:
            yield f"fund:{i}", replace(x, r=x.r+a, wallet=x.wallet-a,
                                       fund=mark(x.fund,i,1))
        if phase == 1:
            yield f"credit:{i}", replace(x, s=x.s+a, fund=mark(x.fund,i,2))
        if mutant == "duplicate_credit" and phase == 2:
            yield f"duplicate_credit:{i}", replace(x, s=x.s+a)
    for i, a in enumerate(REDEEMS):
        phase = x.redeem[i]
        if phase == 0 and x.s >= a:
            yield f"reserve:{i}", replace(x,s=x.s-a,redeem=mark(x.redeem,i,1))
            if mutant == "payout_first" and x.r >= a:
                yield f"payout_first:{i}", replace(x,r=x.r-a,wallet=x.wallet+a)
        if phase == 1:
            if x.r >= a:
                yield f"pay:{i}", replace(x,r=x.r-a,wallet=x.wallet+a,
                                          redeem=mark(x.redeem,i,2))
            yield f"refuse:{i}", replace(x,s=x.s+a,redeem=mark(x.redeem,i,3))
        if mutant == "false_compensation" and phase == 2:
            yield f"false_compensation:{i}", replace(x,s=x.s+a,redeem=mark(x.redeem,i,3))

def explore(mutant=None):
    start=State()
    queue=deque([(start, [])])
    seen={start}
    edges=0
    while queue:
        x, trace=queue.popleft()
        if not valid(x):
            return {"result":"COUNTEREXAMPLE", "trace":trace,
                    "state":x.__dict__, "liabilities":liabilities(x),
                    "states_discovered":len(seen), "edges":edges}
        for label, y in transitions(x, mutant):
            edges+=1
            if y not in seen:
                seen.add(y)
                queue.append((y,trace+[label]))
    return {"result":"PASS_BOUNDED", "states":len(seen), "edges":edges}

def main():
    result={"bounds":{"fund_amounts":FUNDS,"redeem_amounts":REDEEMS,
                      "initial_wallet":TOTAL,"purses":1},
            "reference":explore(),
            "mutants":{m:explore(m) for m in
                       ("duplicate_credit","payout_first","false_compensation")}}
    print(json.dumps(result,indent=2,sort_keys=True))
    if result["reference"]["result"] != "PASS_BOUNDED":
        raise SystemExit(1)
    if any(v["result"] != "COUNTEREXAMPLE" for v in result["mutants"].values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
