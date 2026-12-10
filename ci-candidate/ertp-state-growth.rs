//! #758 bounded state-growth characterization on an isolated in-memory fixture.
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
const CANDIDATE: &str = include_str!("ertp_758_pre_buckets.rho");
const BUCKETED: &str = include_str!("../../casper/src/genesis/resources/ERTP.rho");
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

const SETUP_GROWTH: &str = r#"
for (@factory <- @"bench-factory") {
  new k in {
    @factory!("makeIssuerKit", *k) |
    for (@(brand, mint, issuer) <- k) {
      new q in {
        @issuer!("makeEmptyPurse", *q) |
        for (@(true, purse) <- q) {
          @"growth-kit"!((brand, mint, issuer, purse, Nil))
        }
      }
    }
  }
}
"#;

// Only the latest payment handle remains in the fixture. Prior ledger records
// remain in the issuer; this measures ledger growth, not a client wallet.
const LIVE_GROWTH: &str = r#"
for (@(brand, mint, issuer, purse, _) <- @"growth-kit") {
  new p in {
    @mint!("mintPayment", (brand, 1), *p) |
    for (@(true, payment) <- p) {
      @"growth-kit"!((brand, mint, issuer, purse, payment))
    }
  }
}
"#;
const SPENT_GROWTH: &str = r#"
for (@(brand, mint, issuer, purse, _) <- @"growth-kit") {
  new p in {
    @mint!("mintPayment", (brand, 1), *p) |
    for (@(true, payment) <- p) {
      new d in {
        @purse!("deposit", payment, *d) |
        for (@(true, _) <- d) {
          @"growth-kit"!((brand, mint, issuer, purse, payment))
        }
      }
    }
  }
}
"#;
const OBSERVE_GROWTH: &str = r#"
for (@(_, _, issuer, purse, payment) <<- @"growth-kit") {
  new b, l in {
    @purse!("getCurrentAmount", *b) |
    @issuer!("isLive", payment, *l) |
    for (@(true, x) <- b) { @"growth-balance"!(x) } |
    for (@(true, x) <- l) { @"growth-live"!(x) }
  }
}
"#;
const CLEAR_GROWTH: &str = r#"
for (@_ <- @"growth-balance"; @_ <- @"growth-live") { Nil }
"#;

async fn growth_eval(rt: &RhoRuntime, code: &str, nonce: u64) -> (i64, u128) {
    let mut bytes = [0u8; 32];
    bytes[..8].copy_from_slice(&nonce.to_le_bytes());
    bytes[31] = 0x67;
    let rng = Blake2b512Random::from_init(&bytes);
    let t = Instant::now();
    let result = rt.evaluate(code, &rng).await.expect("growth evaluate");
    let ns = t.elapsed().as_nanos();
    assert!(result.succeeded(), "growth nonce {nonce}: {:?}", result.errors);
    assert!(result.cost.value >= 0);
    (result.cost.value, ns)
}

async fn growth_campaign(label: &str, source: &str, spent: bool) {
    let manager = InMemoryStoreManager::default();
    let (rt, _replay) = measured_runtime(&manager).await;
    let mode = if spent {"spent"} else {"live"};
    println!("GROWTH_BEGIN {label} {mode}");
    run(&rt, &fixture(source), 1).await;
    run(&rt, SETUP_GROWTH, 2).await;
    assert_eq!(data(&rt, "growth-kit").await.len(), 1);
    println!("GROWTH_POINT 0");
    checkpoint(&rt, &manager).await;
    for i in 1u64..=1000 {
        let (phlo, ns) = growth_eval(&rt, if spent {SPENT_GROWTH} else {LIVE_GROWTH}, 10*i).await;
        assert_eq!(data(&rt, "growth-kit").await.len(), 1, "{label}/{mode}/{i} missing continuation");
        println!("GROWTH_OP {i} {phlo} {ns}");
        if [10, 100, 1000].contains(&i) {
            println!("GROWTH_POINT {i}");
            checkpoint(&rt, &manager).await;
            growth_eval(&rt, OBSERVE_GROWTH, 10*i+1).await;
            check(&rt, "growth-balance", Expr::GInt(if spent {i as i64} else {0})).await;
            check(&rt, "growth-live", Expr::GBool(!spent)).await;
            growth_eval(&rt, CLEAR_GROWTH, 10*i+2).await;
        }
    }
    println!("GROWTH_END {label} {mode}");
}

#[test]
fn characterize_nat_issuer_state_growth() {
    const STACK: usize = 32 * 1024 * 1024;
    std::thread::Builder::new().stack_size(STACK).spawn(|| {
        tokio::runtime::Builder::new_multi_thread()
            .worker_threads(2).thread_stack_size(STACK).enable_all().build().unwrap()
            .block_on(async {
                growth_campaign("native", NATIVE, false).await;
                growth_campaign("optimized", CANDIDATE, false).await;
                growth_campaign("bucketed", BUCKETED, false).await;
                growth_campaign("bucketed", BUCKETED, true).await;
                growth_campaign("optimized", CANDIDATE, true).await;
                growth_campaign("native", NATIVE, true).await;
            });
    }).unwrap().join().unwrap();
}
