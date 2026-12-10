"""Fail closed on missing samples; preserve raw paired measurements."""
import csv, json, statistics, sys
from pathlib import Path
out=Path(sys.argv[2]); out.mkdir(exist_ok=True)
rows={}; active=None
for line in Path(sys.argv[1]).read_text().splitlines():
    parts=line.split()
    if not parts: continue
    if "BENCH_BEGIN" in parts:
        i=parts.index("BENCH_BEGIN")
        assert active is None
        active=(parts[i+1],int(parts[i+2]))
        assert active not in rows
        rows[active]={"eval":{},"cp":[],"store":[]}
    elif parts[0]=="BENCH_END":
        assert active==(parts[1],int(parts[2]))
        active=None
    elif parts[0]=="TCB_EVAL":
        assert active
        n,phlo,ns=map(int,parts[1:])
        assert n not in rows[active]["eval"]
        rows[active]["eval"][n]=(phlo,ns)
    elif parts[0]=="TCB_CP":
        assert active
        rows[active]["cp"].append(tuple(map(int,parts[1:])))
    elif parts[0]=="TCB_STORE":
        assert active
        rows[active]["store"].append((parts[1],*map(int,parts[2:])))
assert active is None
assert set(rows)=={(b,t) for b in ("native","rholang","optimized") for t in range(8)}
samples=[]
for (backend,trial),r in sorted(rows.items()):
    assert set(r["eval"])==set(range(1,7))
    assert len(r["cp"])==6 and len(r["store"])==18
    for n,op in enumerate(("install","setup","mint","deposit","withdraw","observe"),1):
        phlo,ns=r["eval"][n]
        cp,reset,events,puts,deletes,values=r["cp"][n-1]
        stores=r["store"][(n-1)*3:n*3]
        assert {x[0] for x in stores}=={"rspace-history","rspace-roots","rspace-cold"}
        samples.append(dict(backend=backend,trial=trial,operation=op,phlo=phlo,eval_ns=ns,
                            checkpoint_ns=cp,reset_ns=reset,events=events,native_puts=puts,
                            native_deletes=deletes,native_value_bytes=values,
                            retained_serialized_bytes=sum(x[2]+x[3] for x in stores)))
with (out/"benchmark-samples.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(samples[0]));w.writeheader();w.writerows(samples)
summary={}
for op in ("install","setup","mint","deposit","withdraw","observe"):
    summary[op]={}
    for metric in ("phlo","eval_ns","checkpoint_ns","reset_ns","retained_serialized_bytes"):
        groups={b:[x[metric] for x in samples if x["backend"]==b and x["trial"]>0 and x["operation"]==op] for b in ("native","rholang","optimized")}
        assert all(len(v)==7 for v in groups.values())
        n,r,o=(statistics.median(groups[b]) for b in ("native","rholang","optimized"))
        summary[op][metric]={"native_median":n,"rholang_median":r,"delta_percent":(r-n)/n*100 if n else None,
                             "optimized_median":o,
                             "optimized_vs_rholang_percent":(o-r)/r*100 if r else None,
                             "optimized_vs_native_percent":(o-n)/n*100 if n else None,
                             "native_samples":groups["native"],"rholang_samples":groups["rholang"],"optimized_samples":groups["optimized"]}
(out/"benchmark-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps({op:summary[op]["phlo"] for op in ("mint","deposit","withdraw")},indent=2))
