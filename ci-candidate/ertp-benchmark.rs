//! #758 paired microbenchmark: exact baseline and narrowed Nat candidate.
 //! The only contract edit is fixture publication. Both execute the same public API.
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


const NATIVE: &str = include_str!("ertp_758_baseline.rho");
const CANDIDATE: &str = include_str!("../../casper/src/genesis/resources/ERTP.rho");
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
fn fixture(source: &str) -> String {
    // Substitute ONLY publication, not business logic or native ledger code.
    let s = replace_once(source,
        "  rs(`rho:registry:insertSigned:secp256k1`),\n  deployerId(`rho:rchain:deployerId`),\n  uriOut\nin {",
        "  fixtureUnused\nin {");
    replace_once(&s,
        "  match (9223372036854775807, bundle+{*ERTP}) {\n    state => {\n      rs!(state, *deployerId, *uriOut)\n    }\n  }",
        "  @\"bench-factory\"!(bundle+{*ERTP})")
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

const SETUP: &str = r#"
for (@factory <- @"bench-factory") {
  new k in {
    @factory!("makeIssuerKit", *k) |
    for (@(brand, mint, issuer) <- k) {
      new q in {
        @issuer!("makeEmptyPurse", *q) |
        for (@(true, purse) <- q) {
          @"bench-kit"!((brand, mint, issuer, purse)) |
          @"bench-setup-ok"!(true)
        }
      }
    }
  }
}
"#;
const MINT: &str = r#"
for (@(brand, mint, issuer, purse) <- @"bench-kit") {
  new p in {
    @mint!("mintPayment", (brand, 7), *p) |
    for (@(true, payment) <- p) {
      @"bench-minted"!((brand, issuer, purse, payment)) |
      @"bench-mint-ok"!(true)
    }
  }
}
"#;
const DEPOSIT: &str = r#"
for (@(brand, issuer, purse, payment) <- @"bench-minted") {
  new d in {
    @purse!("deposit", payment, *d) |
    for (@(true, amount) <- d) {
      @"bench-deposit-ok"!(amount) |
      @"bench-deposited"!((brand, issuer, purse, payment))
    }
  }
}
"#;
const WITHDRAW: &str = r#"
for (@(brand, issuer, purse, spent) <- @"bench-deposited") {
  new w in {
    @purse!("withdraw", (brand, 3), *w) |
    for (@(true, payment) <- w) {
      @"bench-withdrawn"!((issuer, purse, spent, payment)) |
      @"bench-withdraw-ok"!(true)
    }
  }
}
"#;
const OBSERVE: &str = r#"
for (@(issuer, purse, spent, payment) <- @"bench-withdrawn") {
  new b, l, p, a in {
    @purse!("getCurrentAmount", *b) |
    @issuer!("isLive", spent, *l) |
    @issuer!("isLive", payment, *p) |
    @issuer!("getAmountOf", payment, *a) |
    for (@(true, x) <- b) { @"bench-balance"!(x) } |
    for (@(true, x) <- l) { @"bench-spent-live"!(x) } |
    for (@(true, x) <- p) { @"bench-new-live"!(x) } |
    for (@(true, x) <- a) { @"bench-payment-amount"!(x) }
  }
}
"#;

async fn campaign(native: bool, trial: usize) {
    let manager = InMemoryStoreManager::default();
    let (rt, _replay) = measured_runtime(&manager).await;
    let label = if native {"native"} else {"rholang"};
    println!("BENCH_BEGIN {label} {trial}");
    run(&rt, &fixture(if native {NATIVE} else {CANDIDATE}), 1).await;
    checkpoint(&rt, &manager).await;
    run(&rt, SETUP, 2).await;
    check(&rt, "bench-setup-ok", Expr::GBool(true)).await;
    checkpoint(&rt, &manager).await;
    run(&rt, MINT, 3).await;
    check(&rt, "bench-mint-ok", Expr::GBool(true)).await;
    checkpoint(&rt, &manager).await;
    run(&rt, DEPOSIT, 4).await;
    check(&rt, "bench-deposit-ok", Expr::GInt(7)).await;
    checkpoint(&rt, &manager).await;
    run(&rt, WITHDRAW, 5).await;
    check(&rt, "bench-withdraw-ok", Expr::GBool(true)).await;
    checkpoint(&rt, &manager).await;
    run(&rt, OBSERVE, 6).await;
    check(&rt, "bench-balance", Expr::GInt(4)).await;
    check(&rt, "bench-spent-live", Expr::GBool(false)).await;
    check(&rt, "bench-new-live", Expr::GBool(true)).await;
    check(&rt, "bench-payment-amount", Expr::GInt(3)).await;
    checkpoint(&rt, &manager).await;
    println!("BENCH_END {label} {trial}");
}

#[test]
fn paired_nat_public_api_benchmark() {
    const STACK: usize = 32 * 1024 * 1024;
    std::thread::Builder::new().stack_size(STACK).spawn(|| {
        tokio::runtime::Builder::new_multi_thread()
            .worker_threads(2).thread_stack_size(STACK).enable_all().build().unwrap()
            .block_on(async {
                for trial in 0..=7 {
                    if trial % 2 == 0 {
                        campaign(true, trial).await;
                        campaign(false, trial).await;
                    } else {
                        campaign(false, trial).await;
                        campaign(true, trial).await;
                    }
                }
            });
    }).unwrap().join().unwrap();
}
