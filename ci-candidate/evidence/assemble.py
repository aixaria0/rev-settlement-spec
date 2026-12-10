"""Assemble reviewed, non-secret CI evidence from digest-verified GitHub ZIPs."""
import csv, difflib, hashlib, json, re, sys, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
archive=Path(sys.argv[1])
repo="aixaria0/rev-settlement-spec"
records={
 "runtime":(48550687721,149166556422,16409651387,"4678679511abd58ae75dc605314fe73615259dbd","b16e7fa93e37f6af8a84881295dc3681c1f472b9d3e4dabb2e0d0437e8580baa","2027-03-10T12:55:37Z"),
 "formal":(48550687964,149166557415,16407143443,"4678679511abd58ae75dc605314fe73615259dbd","7b0c04fa45b321a0fc4d83cae42720fdda4903556d2f7cc972ca2058c8f04771","2027-03-10T12:55:37Z"),
 "merge":(48555512421,149183545230,16409328665,"d9e74b0245937df652e24da2ff550c2ed164a3da","0dec63fa159a5c915b15f9831d2a663ab83634dacd3c67d4f10f4044ecad3477","2027-03-10T13:22:17Z"),
 "law":(48557669080,149191194633,16413510468,"b177d6b28e0b9b7a6d271e179c1f4c1a85b0721c","95ef11efbec696a2bd691b5f55c84b70487c395f4bfb0f6a965397bedcd8a6e5","2027-03-10T13:33:50Z")}
def sha(b): return hashlib.sha256(b).hexdigest()
def put(name,data):
 p=out/name; p.parent.mkdir(parents=True,exist_ok=True)
 p.write_bytes(data if isinstance(data,bytes) else data.encode())
def text(z,n): return z.read(n).decode()
def lines(z,n): return text(z,n).splitlines()
def dump(name,obj): put(name,json.dumps(obj,indent=2,sort_keys=True)+"\n")
zs={}; manifest={}
for key,(run,job,id,commit,digest,expiry) in records.items():
 p=archive/f"{id}.zip"; assert sha(p.read_bytes())==digest,key
 z=zipfile.ZipFile(p); assert z.testzip() is None,key; zs[key]=z
 manifest[key]={"run_id":run,"job_id":job,"artifact_id":id,"commit":commit,"archive_sha256":digest,"archive_bytes":p.stat().st_size,"expires_at":expiry,"run_url":f"https://github.com/{repo}/actions/runs/{run}","artifact_url":f"https://github.com/{repo}/actions/runs/{run}/artifacts/{id}","job_conclusion":"success","archive_verified":True}
r,f,m,l=(zs[k] for k in ("runtime","formal","merge","law"))
upstream=text(r,"upstream-sha.txt").strip()
assert upstream=="c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e"
# Verify source inputs against the present evidence branch, including all six runtime patches.
for line in lines(m,"inputs.txt"):
 h,path=line.split(None,1)
 if path.startswith("ci-candidate/"): assert sha((root/path).read_bytes())==h,path
for line in lines(f,"sources.txt"):
 h,path=line.split(None,1); assert sha((root/"ci-candidate/formal"/path).read_bytes())==h,path
h,path=lines(l,"inputs.txt")[0].split(None,1)
assert sha((root/path).read_bytes())==h,path
def named_hash(z,n,suffix):
 return next(line.split()[0] for line in lines(z,n) if line.endswith(suffix))
assert named_hash(r,"state-growth-inputs.txt","casper/src/genesis/resources/ERTP.rho")==named_hash(m,"inputs.txt","casper/src/genesis/resources/ERTP.rho")
# Keep measured data, not full logs or transient runner environment dumps.
for name in ["benchmark-summary.json","benchmark-samples.csv","state-growth-summary.json","state-growth-points.csv","state-growth-operations.csv","native-boundary-inventory.json","benchmark-inputs.txt","state-growth-inputs.txt","benchmark-shared-dispatch.txt"]:
 put("runtime/"+name,r.read(name))
growth=json.loads(r.read("state-growth-summary.json"))
assert len(growth)==24
ops=list(csv.DictReader(text(r,"state-growth-operations.csv").splitlines()))
bench=list(csv.DictReader(text(r,"benchmark-samples.csv").splitlines()))
assert len(ops)==6000 and len(bench)==144,(len(ops),len(bench))
inv=json.loads(r.read("native-boundary-inventory.json"))
assert inv["dispatch_arm_count"]==23 and inv["admitted_method_count"]==8
testrows=[]
for name in ["ertp.log","rev-supply.log","narrowed-ertp.log","ertp-replay.log","merge-recovery.log","benchmark.log","bucketed-ertp.log","state-growth.log"]:
 for line in lines(r,name):
  match=re.search(r"test result: ok\. (\d+) passed; (\d+) failed;",line)
  if match: testrows.append({"file":name,"passed":int(match[1]),"failed":int(match[2]),"line":line})
assert sum(x["passed"] for x in testrows)==72 and not any(x["failed"] for x in testrows),testrows
replay=[x for x in lines(r,"ertp-replay.log") if x.startswith("ERTP_REPLAY_ROOT ")]
assert len(replay)==6
roots=[re.search(r"root=([0-9a-f]{64})",x)[1] for x in replay]
assert roots[:3]==roots[3:]
put("runtime/replay-roots.txt","\n".join(replay)+"\n")
dump("runtime/test-results.json",testrows)
formal=[x for x in lines(f,"lean.log") if "axioms" in x]
assert len(formal)==31 and not any("sorryAx" in x for x in formal)
for name in ["lean.log","sources.txt","toolchain.txt"]: put("formal/"+name,f.read(name))
merge=[x for x in lines(m,"merge.log") if x.startswith("ERTP_MERGE reverse=")]
assert len(merge)==2
assert merge[0].replace("reverse=false","reverse=true")==merge[1]
assert "left_rejected=true right_rejected=false left=0 right=7 live=false" in merge[0]
put("merge/results.txt","\n".join(merge)+"\n")
put("merge/inputs.txt",m.read("inputs.txt"))
comparison=json.loads(l.read("comparison.json"))
assert comparison["laws"]==129 and comparison["entries"]==189 and comparison["changed_rows"]==[[129,""]] and comparison["law129_status"]=="proved-model"
assert "ok    the committed law register matches the Lean" in text(l,"emission-check.log")
assert "LAW129_REGISTER_SCOPE PASS" in text(l,"scope-check.log")
for name in ["comparison.json","generated-sha256.txt","inputs.txt","scope-check.log","emission-check.log","toolchain.txt"]: put("law/"+name,l.read(name))
# Generate portable patch from exact verified emissions; no handwritten generated files.
patch=[]
for line in lines(l,"generated-sha256.txt"):
 h,name=line.split(None,1)
 old=l.read("baseline/"+name); new=l.read("generated/"+name)
 assert sha(new)==h,name
 if old!=new:
  p="spec/"+name
  patch.append("diff --git a/"+p+" b/"+p+"\n"+"".join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile="a/"+p,tofile="b/"+p)))
put("law/generated-register.patch","".join(patch))
dump("manifest.json",{"schema":1,"upstream":upstream,"repository":repo,"artifacts":manifest,"claims":{"runtime_test_executions":72,"growth_cycles":6000,"growth_points":24,"benchmark_samples":144,"formal_declaration_audits":31,"merge_replicas":2,"law_entries":189,"law_numbers":129,"changed_law_rows":[129],"archive_sha256_verified":4},"limits":["bounded fixtures, not live network finality","conditional formal models, not concrete runtime refinement","eight admitted methods, not four-method target or code deletion","proposed Law 129 only, pending maintainer decision"]})
print("EVIDENCE_ASSEMBLY PASS: 4 verified ZIPs; source hashes; 72 test executions; 6000 growth cycles; 144 benchmark samples; 31 declarations; 2 merge replicas; 129 laws/189 entries.")
