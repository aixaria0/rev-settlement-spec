"""Strict bounded campaign accounting, without extrapolating to production."""
import csv,json,statistics,sys
from pathlib import Path
out=Path(sys.argv[2])
campaigns={}; active=None; point=None
for line in Path(sys.argv[1]).read_text().splitlines():
    p=line.split()
    if not p: continue
    if "GROWTH_BEGIN" in p:
        i=p.index("GROWTH_BEGIN"); key=tuple(p[i+1:i+3])
        assert active is None and key not in campaigns
        active=key; campaigns[key]={"ops":{},"points":{}}
    elif p[0]=="GROWTH_OP":
        assert active
        i,cost,ns=map(int,p[1:]); ops=campaigns[active]["ops"]
        assert i not in ops
        ops[i]=(cost,ns)
    elif p[0]=="GROWTH_POINT":
        assert active
        point=int(p[1]); points=campaigns[active]["points"]
        assert point not in points
        points[point]={"cp":None,"stores":{}}
    elif p[0]=="TCB_CP":
        assert active and point is not None
        row=campaigns[active]["points"][point]
        assert row["cp"] is None
        row["cp"]=tuple(map(int,p[1:]))
    elif p[0]=="TCB_STORE":
        assert active and point is not None
        stores=campaigns[active]["points"][point]["stores"]
        assert p[1] not in stores
        stores[p[1]]=tuple(map(int,p[2:]))
    elif p[0]=="GROWTH_END":
        assert active==tuple(p[1:3])
        active=None;point=None
assert active is None
assert set(campaigns)=={(b,m) for b in ("native","optimized","bucketed") for m in ("live","spent")}
rows=[]; raw=[]
for (backend,mode),c in sorted(campaigns.items()):
    assert set(c["ops"])==set(range(1,1001))
    assert set(c["points"])=={0,10,100,1000}
    for i,(phlo,ns) in sorted(c["ops"].items()):
        raw.append(dict(backend=backend,mode=mode,iteration=i,phlo=phlo,eval_ns=ns))
    base=None
    for n,point in sorted(c["points"].items()):
        assert set(point["stores"])=={"rspace-history","rspace-roots","rspace-cold"}
        assert point["cp"] is not None
        cp,reset,events,puts,deletes,values=point["cp"]
        size=sum(k+v for _,k,v in point["stores"].values())
        if base is None: base=size
        tail=[c["ops"][i] for i in range(max(1,n-9),n+1)]
        rows.append(dict(backend=backend,mode=mode,payments_issued=n,
                         live_payments=n if mode=="live" else 0,
                         spent_payments=n if mode=="spent" else 0,
                         expected_purse_balance=n if mode=="spent" else 0,
                         retained_serialized_bytes=size,bytes_above_setup=size-base,
                         checkpoint_ns=cp,reset_ns=reset,checkpoint_events=events,
                         native_puts=puts,native_deletes=deletes,native_value_bytes=values,
                         recent_phlo_median=statistics.median(x[0] for x in tail) if tail else None,
                         recent_eval_ns_median=statistics.median(x[1] for x in tail) if tail else None))
for name,data in [("state-growth-points.csv",rows),("state-growth-operations.csv",raw)]:
    with (out/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
(out/"state-growth-summary.json").write_text(json.dumps(rows,indent=2)+"\n")
print(json.dumps(rows,indent=2))
