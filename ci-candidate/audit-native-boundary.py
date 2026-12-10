"""Source inventory, not a runtime authority or reachability proof."""
import json, re, sys
from pathlib import Path

root=Path(sys.argv[1])
rho=(root/"casper/src/genesis/resources/ERTP.rho").read_text()
rust=(root/"rholang/src/system_processes.rs").read_text()
body=rust.split("    fn ertp(&self) -> ScalaBodyFn {",1)[1]
marker="// **Price the ledger leaf the arm will write or decode**"
guard,dispatch=body.split(marker,1)
guard=guard.rsplit("match op {",1)[1]
settlement={"revBrand","revFund","revRedeem","revWithdraw"}
support={"makePurse","balance","deposit","isLive"}
expected=settlement|support
guard_names=set(re.findall(r'"([A-Za-z][A-Za-z0-9]*)"',guard))
assert guard_names==expected, guard_names
assert 'ertp_name(brand)? != rev_brand()' in guard
assert '_ => return Err(illegal_arg("unsupported native ERTP method"))' in guard
dispatch=dispatch.split("match op {",2)[2]
# Capture the method arms of this dispatcher only.
arms=set(re.findall(r'^                    "([A-Za-z][A-Za-z0-9]*)" => \{',dispatch.split('\n    fn ',1)[0],re.M))
assert expected <= arms,arms
assert {"makeKit","mint","withdraw","burn","getAssetKind","setCanonical","bagCanonical"} <= arms
factory=rho.split('  contract internalMakeKit(',1)[1].split('  contract internalKit(',1)[0]
assert '"nat" => ' in factory and '"set" => ' not in factory and '"copyBag" => ' not in factory
rev=rho.split('  contract ERTP(@"getRevIssuer", ret)',1)[1]
for name in ("revBrand","revFund","revRedeem","revWithdraw","makePurse","isLive"):
    assert 'Ledger!("'+name+'"' in rev,name
assert 'internalPurse!(*Ledger, "nat", revBrand' in rev
assert 'internalBalance!(*Ledger, "nat", revBrand' in rev
purse=rho.split('  contract internalPurse(',1)[1].split('  contract ERTP(@"makeIssuerKit", ret)',1)[0]
assert 'internalBalance!(backend,' in purse
assert 'internalDeposit!(backend,' in purse
balance=rho.split('  contract internalBalance(',1)[1].split('  contract internalDeposit(',1)[0]
deposit=rho.split('  contract internalDeposit(',1)[1].split('  contract internalMakePayment(',1)[0]
assert '@backend!("balance"' in balance
assert '@backend!("deposit"' in deposit
report={"schema":1,"kind":"source_inventory_only","retained_dispatch_methods":sorted(expected),
        "dispatch_arm_count":len(arms),"admitted_method_count":len(expected),
        "retired_dispatch_bodies":sorted(arms-expected),
        "rev_object_dependencies":{"makeEmptyPurse":["makePurse"],"getCurrentAmount":["balance"],
        "getAmountOf":["balance"],"deposit/receive":["deposit"],"isLive":["isLive"]},
        "four_method_target":"open_architectural_decision",
        "non_claims":["runtime reachability proof","native code deletion","leaf layout migration","four-method implementation"]}
print(json.dumps(report,indent=2))
