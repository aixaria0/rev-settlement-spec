"""Validate synthetic logical observations; no runtime access or mutations."""
import json
from pathlib import Path
MAX=(1<<63)-1

def validate(x):
    errors=[]
    values=[x["reserve"],x["external"],x["genesis_total"]]
    records=x["purses"]+x["payments"]+x["obligations"]
    values += [r["amount"] for r in records]
    if any(type(v) is not int or not 0<=v<=MAX for v in values):
        return {"errors":["amount_domain"]}
    ids=[r["id"] for r in records]
    if len(set(ids))!=len(ids): errors.append("identity_uniqueness")
    if not x["domain"] or any(r["domain"]!=x["domain"] for r in records):
        errors.append("genesis_domain")
    if any(r["life"] not in ("live","spent") for r in x["payments"]):
        errors.append("payment_lifecycle")
    if any(r["life"]=="spent" and r["amount"]!=0 for r in x["payments"]):
        errors.append("spent_claim")
    if any(r["phase"] not in ("funded_uncredited","reserved_unpaid","refused_unrestored","terminal") for r in x["obligations"]):
        errors.append("obligation_phase")
    s=sum(r["amount"] for r in x["purses"])+sum(r["amount"] for r in x["payments"] if r["life"]=="live")
    f=sum(r["amount"] for r in x["obligations"] if r["phase"]=="funded_uncredited")
    p=sum(r["amount"] for r in x["obligations"] if r["phase"] in ("reserved_unpaid","refused_unrestored"))
    r=x["reserve"]; e=x["external"]
    if r+e!=x["genesis_total"]: errors.append("native_conservation")
    if r<s+f+p: errors.append("backing")
    return {"errors":sorted(errors),"projection":{"R":r,"E":e,"S":s,"F":f,"P":p,"margin":r-s-f-p}}

def main():
    from copy import deepcopy
    # Synthetic, unit-sized claims; no real keys, addresses or credentials.
    def rec(i,a,**kw):return {"id":i,"amount":a,"domain":"fixture",**kw}
    base={"domain":"fixture","reserve":7,"external":3,"genesis_total":10,
          "purses":[rec("p0",2),rec("p1",0)],
          "payments":[rec("t0",1,life="live"),rec("t1",0,life="live"),rec("t2",0,life="spent")],
          "obligations":[rec("f0",1,phase="funded_uncredited"),rec("r0",2,phase="reserved_unpaid"),
                         rec("r1",1,phase="refused_unrestored"),rec("r2",1,phase="terminal")]}
    a=validate(base)
    assert a=={"errors":[],"projection":{"R":7,"E":3,"S":3,"F":1,"P":3,"margin":0}},a
    reordered=deepcopy(base)
    for k in ("purses","payments","obligations"): reordered[k].reverse()
    assert validate(reordered)==a
    # Check malformed synthetic observations only.
    cases={}
    for name,modify,expected in [
        ("negative_amount",lambda x:x["purses"][0].update(amount=-1),"amount_domain"),
        ("out_of_range_amount",lambda x:x["purses"][0].update(amount=MAX+1),"amount_domain"),
        ("duplicate_identity",lambda x:x["purses"].append(x["purses"][1].copy()),"identity_uniqueness"),
        ("wrong_domain",lambda x:x["payments"][0].update(domain="other_fixture"),"genesis_domain"),
        ("invalid_lifecycle",lambda x:x["payments"][0].update(life="unknown"),"payment_lifecycle"),
        ("spent_claim",lambda x:x["payments"][2].update(amount=1),"spent_claim"),
        ("invalid_phase",lambda x:x["obligations"][0].update(phase="unknown"),"obligation_phase"),
        ("native_total_mismatch",lambda x:x.update(external=2),"native_conservation"),
        ("underbacked_snapshot",lambda x:x.update(reserve=6,external=4),"backing"),
    ]:
        x=deepcopy(base);modify(x);result=validate(x)
        assert expected in result["errors"],(name,result)
        cases[name]=result["errors"]
    result={"scope":"synthetic logical observation validation only","reference":a,
            "order_independent_aggregate":True,"invalid_fixtures_rejected":cases}
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":main()
