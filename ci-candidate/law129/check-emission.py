"""Compare generated law TSV against the pinned committed register."""
import csv
import json
import sys
from pathlib import Path

base, candidate, evidence = map(Path, sys.argv[1:4])
def rows(p):
    with p.open(encoding="utf-8", newline="") as f:
        reader=csv.DictReader(f,delimiter="\t",quoting=csv.QUOTE_NONE)
        result={}
        for row in reader:
            assert None not in row and all(v is not None for v in row.values()), "malformed row"
            key=(int(row["number"]),row["clause"])
            assert key not in result, key
            result[key]=row
        return reader.fieldnames,result
bh,b=rows(base)
ch,c=rows(candidate)
assert bh==ch, "schema changed"
assert set(b)==set(c), "law keys changed"
assert len(c)==189 and {n for n,_ in c}==set(range(1,130))
changed=sorted(k for k in c if b[k]!=c[k])
summary={"laws":129,"entries":len(c),"changed_rows":changed,
         "law129_status":c[(129,"")]["status"],
         "law129_changed_fields":[k for k in ch if b[(129,"")][k]!=c[(129,"")][k]]}
(evidence/"comparison.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
assert changed==[(129,"")], "unexpected committed-baseline drift; inspect comparison.json"
assert c[(129,"")]["status"]=="proved-model"
for k,expected in {"formal":"Rchain.Amount.law129_statement","mutant":"Rchain.Amount.law129_mutant","falsifier":"Rchain.Amount.law129_falsifier"}.items():
    assert c[(129,"")][k]==expected,(k,c[(129,"")][k])
assert "Rchain.Amount.AmountAlgebra" in c[(129,"")]["declarations"]
assert "nat_kit_caps_total_supply_and_releases_capacity_only_after_burn" in c[(129,"")]["rustWitness"]
print("LAW129_REGISTER_SCOPE PASS")
