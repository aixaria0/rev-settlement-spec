"""Reproduce the supplementary metrics from the unmodified CI summary."""
import json
import statistics
from pathlib import Path
root=Path(__file__).resolve().parent
report=json.loads((root/"summary.json").read_text())
def stat(values):
    return {"min":min(values),"median":statistics.median(values),"max":max(values)}
extra={}
for backend,data in report["backends"].items():
    rows=data["samples"]
    extra[backend]={
      "initial_checkpoint_retained_bytes":stat([r["checkpoints"][0]["retained_bytes"] for r in rows]),
      "retained_byte_growth_after_setup":stat([r["checkpoints"][-1]["retained_bytes"]-r["checkpoints"][0]["retained_bytes"] for r in rows]),
      "installation_eval_ns":stat([sum(e["ns"] for e in r["evals"] if e["step"]<4) for r in rows]),
      "common_eval_ns":stat([sum(e["ns"] for e in r["evals"] if e["step"]>=4) for r in rows]),
      "purchase_eval_ns":stat([next(e["ns"] for e in r["evals"] if e["step"]==20) for r in rows]),
      "refund_eval_ns":stat([next(e["ns"] for e in r["evals"] if e["step"]==40) for r in rows]),
      "eval_plus_checkpoint_reset_ns":stat([r["totals"]["eval_ns"]+r["totals"]["checkpoint_reset_ns"] for r in rows]),
    }
print(json.dumps(extra,sort_keys=True,indent=2))
