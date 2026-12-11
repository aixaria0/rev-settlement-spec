"""Reproducible lexical inventory, not a whole-program call graph."""
import csv, json, re, subprocess, sys
from pathlib import Path
repo=Path(sys.argv[1])
out=Path(__file__).resolve().parent
refs={"baseline":"c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e",
      "draft":"d3d27d7892ff6c26710f1d34342431f37cc6cbfe"}
patterns={
    "native_ledger_urn":r"rho:rchain:ertp:ledger",
    "state_prefix":r"\bPREFIX_ERTP\b",
    "support_method_literal":r'"(?:makePurse|balance|deposit|isLive)"',
    "settlement_method_literal":r'"(?:revBrand|revFund|revRedeem|revWithdraw)"',
}
# Restrict generic method literals to ERTP-specific runtime/test files;
# other occurrences of balance/deposit are not evidence of dependency.
core={"casper/src/genesis/resources/ERTP.rho","casper/tests/ertp.rs",
      "rholang/src/system_processes.rs","rholang/src/native_state.rs"}
suffixes=(".rs",".rho",".lean",".tsv",".md")
def git(*args):return subprocess.check_output(["git","-C",str(repo),*args])
rows=[]
summary={}
for label,ref in refs.items():
    assert git("rev-parse",ref).decode().strip()==ref
    files=git("ls-tree","-r","--name-only",ref).decode().splitlines()
    # Grep at the exact commit, not the possibly modified worktree.
    for key,pattern in patterns.items():
        if key.endswith("method_literal"):
            paths=sorted(core)
        else:
            paths=[p for p in files if p.endswith(suffixes) and not p.startswith("spec/audit/evidence/ertp-758-decision-")]
        # One grep across the tracked tree for each category; filter extensions afterwards.
        gp=pattern.replace(r"\b","").replace("(?:","(")
        proc=subprocess.run(["git","-C",str(repo),"grep","-n","-I","-E",gp,ref,"--",*(paths if key.endswith("method_literal") else [])],capture_output=True,text=True)
        assert proc.returncode in (0,1),proc.stderr
        found=[]
        for line in proc.stdout.splitlines():
            if not line.startswith(ref+":"):continue
            path,num,content=line[len(ref)+1:].split(":",2)
            if path not in paths or not re.search(pattern,content):continue
            found.append((path,int(num),content.strip()))
        for p,n,c in found:rows.append((label,key,p,n,c))
        summary.setdefault(label,{})[key]={"files":len({p for p,n,c in found}),"matching_lines":len(found),"paths":sorted({p for p,n,c in found})}
    text=git("show",ref+":casper/src/genesis/resources/ERTP.rho").decode()
    # Report exact literal direct calls; indirect object wrappers are separately reviewed.
    direct=[{"line":i,"method":m.group(1),"source":line.strip()} for i,line in enumerate(text.splitlines(),1) for m in re.finditer(r'Ledger!\("(makePurse|balance|deposit|isLive|revBrand|revFund|revRedeem|revWithdraw)"',line)]
    summary[label]["direct_ledger_calls"]=direct
with (out/"source-inventory.tsv").open("w",newline="") as f:
    w=csv.writer(f,delimiter="\t",lineterminator="\n")
    w.writerow(["revision","category","path","line","source"]);w.writerows(rows)
(out/"source-inventory.json").write_text(json.dumps({"pins":refs,"scope":"lexical source inventory; excludes candidate evidence copies; no external client inventory","results":summary},indent=2)+"\n")
for label,groups in summary.items():
    print(label)
    for name,g in groups.items():
        print(name,len(g) if isinstance(g,list) else (g["files"],g["matching_lines"]))
