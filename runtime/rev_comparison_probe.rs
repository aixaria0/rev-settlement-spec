//! Same Rholang workload, real native-backed Nat ERTP and synthetic Rholang Nat.
//! Local fixture-only install; no real REV, registry, Casper or network.
mod common;
use std::sync::Arc;
use std::time::Instant;
use rchain_models::runtime::{BindPattern, ListParWithRandom, TaggedContinuation};
use rchain_rholang::storage::RhoMatch;
use rchain_rspace::factory::create_history_repository;
use rchain_rspace::hot_store::InMemHotStore;
use rchain_rspace::rspace::RSpace;
use rchain_rspace::native_store::{NativeStoreAction, PREFIX_ERTP};
use rchain_shared::store_manager::{InMemoryStoreManager, KeyValueStoreManager};
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::sorted::SortedProc;
use rchain_rholang::runtime::{RhoRuntime, ReplayRhoRuntime};

const NATIVE: &str = include_str!("../../casper/src/genesis/resources/ERTP.rho");
const PROTO: &str = include_str!("rev_prototype/issuer.rho");
const NA: &str = include_str!("rev_comparison/native_adapter.rho");
const PA: &str = include_str!("rev_comparison/prototype_adapter.rho");
const SETUP: &str = include_str!("rev_comparison/setup.rho");
const PURCHASE: &str = include_str!("rev_comparison/purchase.rho");
const OBSERVE: &str = include_str!("rev_comparison/observe.rho");
const RETRY: &str = include_str!("rev_comparison/retry.rho");
const CLEAR: &str = include_str!("rev_comparison/clear.rho");

// Identical upstream fixture assembly, with a retained store manager.
async fn measured_runtime(manager: &InMemoryStoreManager) -> (RhoRuntime, ReplayRhoRuntime) {
    let history = create_history_repository::<SortedProc, BindPattern,
        ListParWithRandom, TaggedContinuation>(manager, "rspace").await.unwrap();
    let reader = history.get_history_reader(history.root()).await;
    let hot = Arc::new(InMemHotStore::new(reader.base()));
    let (play, replay) = RSpace::create_with_replay(history.clone(), hot, Arc::new(RhoMatch));
    let rt = RhoRuntime::create(play, history.clone(), SortedProc::default()).await.unwrap();
    let rp = ReplayRhoRuntime::create(Arc::new(replay), history, SortedProc::default()).await.unwrap();
    (rt, rp)
}
fn seed(n: u8) -> Blake2b512Random { Blake2b512Random::from_init(&[n;32]) }
fn chan(name: &str) -> SortedProc {
    SortedProc::new(from_expr(Expr::GString(name.to_owned())))
}
async fn data(rt: &RhoRuntime, name: &str) -> Vec<Par> {
    rt.get_data_par(&chan(name)).await.unwrap()
}
async fn run(rt: &RhoRuntime, code: &str, n: u8) {
    let start=Instant::now();
    let result = rt.evaluate(code, &seed(n)).await.expect("evaluate comparison");
    let elapsed=start.elapsed().as_nanos();
    assert!(result.succeeded(), "step {n}: {:?}", result.errors);
    assert!(result.cost.value >= 0);
    println!("TCB_EVAL {n} {} {elapsed}", result.cost.value);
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
async fn checkpoint(rt: &RhoRuntime, manager: &InMemoryStoreManager) {
    let t=Instant::now();
    let cp=rt.create_checkpoint().await.unwrap();
    let cp_ns=t.elapsed().as_nanos();
    let mut puts=0;
    let mut deletes=0;
    let mut values=0;
    for action in rt.last_native_changes() {
        match action {
            NativeStoreAction::Put {prefix,value,..} if prefix==PREFIX_ERTP => {
                puts+=1; values+=value.len();
            }
            NativeStoreAction::Delete {prefix,..} if prefix==PREFIX_ERTP => {deletes+=1;}
            _=>{}
        }
    }
    let t=Instant::now();
    rt.reset(cp.root).await.unwrap();
    let reset_ns=t.elapsed().as_nanos();
    println!("TCB_CP {cp_ns} {reset_ns} {} {puts} {deletes} {values}",cp.log.len());
    // Retained serialized key/value payload, including history, not live-root
    // footprint, physical disk usage, allocator overhead or peak RSS.
    for name in ["rspace-history","rspace-roots","rspace-cold"] {
        let store=manager.store(name).await.unwrap();
        let entries=store.lock().await.entries().unwrap();
        let keys: usize=entries.iter().map(|(k,_)|k.len()).sum();
        let values: usize=entries.iter().map(|(_,v)|v.len()).sum();
        println!("TCB_STORE {name} {} {keys} {values}", entries.len());
    }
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
async fn purchase(rt: &RhoRuntime, manager: &InMemoryStoreManager, n: u8, outcome: &str) {
    run(rt,PURCHASE,n).await;
    check(rt,"comparison-outcome",Expr::GString(outcome.to_owned())).await;
    assert_eq!(data(rt,"comparison-offer").await.len(),1);
    // Consume the observation, then attempt the same offer's deposit after reset.
    run(rt,r#"for (@_ <- @"comparison-outcome") { Nil }"#,n+1).await;
    checkpoint(rt,manager).await;
    run(rt,RETRY,n+2).await;
    check(rt,"comparison-retry",Expr::GBool(false)).await;
    check(rt,"comparison-live",Expr::GBool(false)).await;
    run(rt,r#"for (@_ <- @"comparison-retry"; @_ <- @"comparison-live") { Nil }"#,n+3).await;
}
async fn campaign(native: bool, trial: usize) -> Vec<[i64;4]> {
    let manager=InMemoryStoreManager::default();
    let (rt,_replay) = measured_runtime(&manager).await;
    let backend=if native {"native"} else {"rholang"};
    println!("TCB_BEGIN {backend} {trial}");
    initialize(&rt,native).await;
    checkpoint(&rt,&manager).await;
    let initial=observe(&rt,10,[10,0,0,1]).await;
    purchase(&rt,&manager,20,"Bought").await;
    let bought=observe(&rt,30,[7,1,3,0]).await;
    purchase(&rt,&manager,40,"SoldOut").await;
    let refunded=observe(&rt,50,[7,1,3,0]).await;
    checkpoint(&rt,&manager).await;
    let recovered=observe(&rt,60,[7,1,3,0]).await;
    checkpoint(&rt,&manager).await;
    println!("TCB_END {backend} {trial}");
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
                    // One warm-up pair and seven measured pairs; alternate order.
                    assert_eq!(campaign(true,0).await,campaign(false,0).await);
                    for trial in 1..=7 {
                        let (native,prototype)=if trial%2==1 {
                            (campaign(true,trial).await,campaign(false,trial).await)
                        } else {
                            let prototype=campaign(false,trial).await;
                            (campaign(true,trial).await,prototype)
                        };
                        assert_eq!(native,prototype);
                        println!("common observations [wallet,closet,proceeds,stock] trial {trial}: {native:?}");
                    }
                })
        })
        .expect("spawn comparison thread")
        .join()
        .expect("comparison thread panicked");
}
