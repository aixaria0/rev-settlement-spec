"""Strict parser for the instrumented common-workload test; no imputation."""
import json
import re
import statistics
import sys
from pathlib import Path

STORE_NAMES = {"rspace-history", "rspace-roots", "rspace-cold"}
COMMON_STEPS = [4,10,11,20,21,22,23,30,31,40,41,42,43,50,51,60,61]

def summarize(log):
    samples, current, key = {}, None, None
    for line in log.splitlines():
        m=re.search(r"\b(TCB_(?:BEGIN|END|EVAL|CP|STORE)) ([^\r\n]+)",line)
        if not m:
            continue
        kind, tail=m.groups()
        parts=tail.strip().split()
        if kind=="TCB_BEGIN":
            assert current is None
            key=(parts[0],int(parts[1]))
            assert key not in samples
            current={"evals":[],"checkpoints":[]}
        elif kind=="TCB_END":
            assert current is not None and key==(parts[0],int(parts[1]))
            samples[key]=current
            current=None
        elif kind=="TCB_EVAL":
            assert current is not None and len(parts)==3
            step,phlo,ns=map(int,parts)
            assert phlo>=0 and ns>0
            current["evals"].append({"step":step,"phlo":phlo,"ns":ns})
        elif kind=="TCB_CP":
            assert current is not None and len(parts)==6
            vals=list(map(int,parts))
            assert min(vals)>=0
            current["checkpoints"].append(dict(zip(("checkpoint_ns","reset_ns","trace_events","ertp_puts","ertp_deletes","ertp_value_bytes"),vals),stores={}))
        elif kind=="TCB_STORE":
            assert current is not None and len(parts)==4
            name=parts[0]
            stores=current["checkpoints"][-1]["stores"]
            assert name in STORE_NAMES and name not in stores
            vals=list(map(int,parts[1:]))
            assert min(vals)>=0
            stores[name]=dict(zip(("records","key_bytes","value_bytes"),vals))
    assert current is None
    assert set(samples)=={(b,t) for b in ("native","rholang") for t in range(8)}
    result={}
    for backend in ("native","rholang"):
        rows=[]
        for trial in range(8):
            r=samples[backend,trial]
            expected=([1,2] if backend=="native" else [1,2,3])+COMMON_STEPS
            assert [e["step"] for e in r["evals"]]==expected
            assert len(r["checkpoints"])==5
            for cp in r["checkpoints"]:
                assert set(cp["stores"])==STORE_NAMES
                cp["retained_bytes"]=sum(s["key_bytes"]+s["value_bytes"] for s in cp["stores"].values())
            if backend=="native":
                assert sum(c["ertp_puts"] for c in r["checkpoints"])>0
            else:
                assert all(c["ertp_puts"]==c["ertp_deletes"]==c["ertp_value_bytes"]==0 for c in r["checkpoints"])
            r["trial"]=trial
            r["totals"]={
                "installation_phlo":sum(e["phlo"] for e in r["evals"] if e["step"]<4),
                "common_workload_phlo":sum(e["phlo"] for e in r["evals"] if e["step"]>=4),
                "purchase_phlo":next(e["phlo"] for e in r["evals"] if e["step"]==20),
                "refund_phlo":next(e["phlo"] for e in r["evals"] if e["step"]==40),
                "eval_ns":sum(e["ns"] for e in r["evals"]),
                "checkpoint_reset_ns":sum(c["checkpoint_ns"]+c["reset_ns"] for c in r["checkpoints"]),
                "trace_events":sum(c["trace_events"] for c in r["checkpoints"]),
                "ertp_puts":sum(c["ertp_puts"] for c in r["checkpoints"]),
                "ertp_deletes":sum(c["ertp_deletes"] for c in r["checkpoints"]),
                "ertp_value_bytes":sum(c["ertp_value_bytes"] for c in r["checkpoints"]),
                "final_retained_bytes":r["checkpoints"][-1]["retained_bytes"],
                "final_records":sum(s["records"] for s in r["checkpoints"][-1]["stores"].values()),
            }
            assert r["totals"]["common_workload_phlo"]>0
            rows.append(r)
        measured=rows[1:]
        result[backend]={"warmup":rows[0],"samples":measured,"summary":{}}
        for metric in measured[0]["totals"]:
            values=[r["totals"][metric] for r in measured]
            result[backend]["summary"][metric]={"min":min(values),"median":statistics.median(values),"max":max(values)}
    return {"scope":"isolated same-runtime Nat workload; retained serialized KV history, not disk/RSS/current root","measured_pairs":7,"warmup_pairs":1,"backends":result}

if __name__=="__main__":
    report=summarize(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v["summary"] for k,v in report["backends"].items()},indent=2))
