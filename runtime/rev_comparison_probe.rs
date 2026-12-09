//! Same Rholang workload, real native-backed Nat ERTP and synthetic Rholang Nat.
//! Local fixture-only install; no real REV, registry, Casper or network.
mod common;
use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::sorted::SortedProc;
use rchain_rholang::runtime::RhoRuntime;

const NATIVE: &str = include_str!("../../casper/src/genesis/resources/ERTP.rho");
const PROTO: &str = include_str!("rev_prototype/issuer.rho");
const NA: &str = include_str!("rev_comparison/native_adapter.rho");
const PA: &str = include_str!("rev_comparison/prototype_adapter.rho");
const SETUP: &str = include_str!("rev_comparison/setup.rho");
const PURCHASE: &str = include_str!("rev_comparison/purchase.rho");
const OBSERVE: &str = include_str!("rev_comparison/observe.rho");
const RETRY: &str = include_str!("rev_comparison/retry.rho");
const CLEAR: &str = include_str!("rev_comparison/clear.rho");

fn seed(n: u8) -> Blake2b512Random { Blake2b512Random::from_init(&[n;32]) }
fn chan(name: &str) -> SortedProc {
    SortedProc::new(from_expr(Expr::GString(name.to_owned())))
}
async fn data(rt: &RhoRuntime, name: &str) -> Vec<Par> {
    rt.get_data_par(&chan(name)).await.unwrap()
}
async fn run(rt: &RhoRuntime, code: &str, n: u8) {
    let result = rt.evaluate(code, &seed(n)).await.expect("evaluate comparison");
    assert!(result.succeeded(), "step {n}: {:?}", result.errors);
}
async fn check(rt: &RhoRuntime, name: &str, want: Expr) {
    assert_eq!(data(rt, name).await, vec![from_expr(want)], "{name}");
}
fn replace_once(source: &str, from: &str, to: &str) -> String {
    assert_eq!(source.matches(from).count(),1,"fixture anchor: {from}");
    source.replace(from,to)
}
fn native_fixture() -> String {
    // Substitute ONLY publication, not business logic or native ledger code.
    let s = replace_once(NATIVE,
        "  rs(`rho:registry:insertSigned:secp256k1`),\n  deployerId(`rho:rchain:deployerId`),\n  uriOut\nin {",
        "  fixtureUnused\nin {");
    replace_once(&s,
        "  match (9223372036854775807, bundle+{*ERTP}) {\n    state => {\n      rs!(state, *deployerId, *uriOut)\n    }\n  }",
        "  @\"comparison-native-factory\"!(bundle+{*ERTP})")
}
async fn initialize(rt: &RhoRuntime, native: bool) {
    if native {
        run(rt, &native_fixture(), 1).await;
        run(rt, NA, 2).await;
    } else {
        for (tag,n) in [("comparison-money-kit",1),("comparison-widget-kit",2)] {
            let code = replace_once(PROTO,"@\"prototype-kit\"",&format!("@\"{tag}\""));
            run(rt, &code, n).await;
        }
        run(rt, PA, 3).await;
    }
    assert_eq!(data(rt, "comparison-adapters").await.len(),1);
    run(rt, SETUP, 4).await;
    check(rt,"comparison-setup",Expr::GBool(true)).await;
}
async fn checkpoint(rt: &RhoRuntime) {
    let root = rt.create_checkpoint().await.unwrap().root;
    rt.reset(root).await.unwrap();
}
async fn observe(rt: &RhoRuntime, n: u8, expected: [i64;4]) -> [i64;4] {
    run(rt, OBSERVE,n).await;
    let channels = ["comparison-wallet","comparison-closet","comparison-proceeds","comparison-stock"];
    for (name,value) in channels.iter().zip(expected) {
        check(rt,name,Expr::GInt(value)).await;
    }
    // Return the decoded observation only after checking it, not a synthetic balance.
    let mut actual=[0;4];
    for (i,name) in channels.iter().enumerate() {
        let values=data(rt,name).await;
        match values[0].exprs.as_slice() {
            [Expr::GInt(v)] => actual[i]=*v,
            _ => panic!("expected integer observation: {name}"),
        }
    }
    run(rt,CLEAR,n+1).await;
    actual
}
async fn purchase(rt: &RhoRuntime, n: u8, outcome: &str) {
    run(rt,PURCHASE,n).await;
    check(rt,"comparison-outcome",Expr::GString(outcome.to_owned())).await;
    assert_eq!(data(rt,"comparison-offer").await.len(),1);
    // Consume the observation, then attempt the same offer's deposit after reset.
    run(rt,r#"for (@_ <- @"comparison-outcome") { Nil }"#,n+1).await;
    checkpoint(rt).await;
    run(rt,RETRY,n+2).await;
    check(rt,"comparison-retry",Expr::GBool(false)).await;
    check(rt,"comparison-live",Expr::GBool(false)).await;
    run(rt,r#"for (@_ <- @"comparison-retry"; @_ <- @"comparison-live") { Nil }"#,n+3).await;
}
async fn campaign(native: bool) -> Vec<[i64;4]> {
    let (rt,_) = build_runtime_pair().await;
    initialize(&rt,native).await;
    checkpoint(&rt).await;
    let initial=observe(&rt,10,[10,0,0,1]).await;
    purchase(&rt,20,"Bought").await;
    let bought=observe(&rt,30,[7,1,3,0]).await;
    purchase(&rt,40,"SoldOut").await;
    let refunded=observe(&rt,50,[7,1,3,0]).await;
    checkpoint(&rt).await;
    let recovered=observe(&rt,60,[7,1,3,0]).await;
    vec![initial,bought,refunded,recovered]
}
// Match upstream casper/tests/ertp.rs::with_big_stack at the pinned revision:
// blessed contracts require the node's 32 MiB stack for parse/normalization.
// This applies equally to both campaigns and changes no acceptance condition.
#[test]
fn common_purchase_refund_recovery_and_spent_offer() {
    const STACK: usize = 32 * 1024 * 1024;
    std::thread::Builder::new()
        .stack_size(STACK)
        .spawn(|| {
            tokio::runtime::Builder::new_multi_thread()
                .thread_stack_size(STACK)
                .enable_all()
                .build()
                .expect("comparison runtime")
                .block_on(async {
                    let native=campaign(true).await;
                    let prototype=campaign(false).await;
                    assert_eq!(native,prototype);
                    println!("common observations [wallet,closet,proceeds,stock]: {native:?}");
                })
        })
        .expect("spawn comparison thread")
        .join()
        .expect("comparison thread panicked");
}
