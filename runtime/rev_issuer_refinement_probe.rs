//! Checkpoint-level observations on the isolated synthetic Nat issuer.
//! No production reserve, live network, or distributed merge claim.
mod common;

use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::sorted::SortedProc;
use rchain_rholang::runtime::{RhoRuntime, ReplayRhoRuntime};
use rchain_rspace::history::history::empty_root_hash_value;

const ISSUER: &str = include_str!("rev_prototype/issuer.rho");
const SETUP: &str = include_str!("rev_prototype/setup.rho");
const COMPETE: &str = include_str!("rev_prototype/compete.rho");
const RETRY: &str = include_str!("rev_prototype/retry.rho");
const REFUSAL: &str = include_str!("rev_prototype/refusal.rho");
const BOUND: &str = include_str!("rev_prototype/bound.rho");
const WITHDRAW: &str = include_str!("rev_issuer_refinement/withdraw.rho");
const DEPOSIT: &str = include_str!("rev_issuer_refinement/deposit_discard_reply.rho");
const OBSERVE: &str = include_str!("rev_issuer_refinement/observe_spent.rho");

fn seed(n: u8) -> Blake2b512Random { Blake2b512Random::from_init(&[n;32]) }
fn chan(name: &str) -> SortedProc {
    SortedProc::new(from_expr(Expr::GString(name.to_string())))
}
async fn data(rt: &RhoRuntime, name: &str) -> Vec<Par> {
    rt.get_data_par(&chan(name)).await.unwrap()
}
async fn run(rt: &RhoRuntime, term: &str, n: u8) {
    let result = rt.evaluate(term, &seed(n)).await.unwrap();
    assert!(result.succeeded(), "{:?}", result.errors);
}
async fn check(rt: &RhoRuntime, name: &str, expected: Expr) {
    assert_eq!(data(rt, name).await, vec![from_expr(expected)], "{name}");
}
async fn setup(rt: &RhoRuntime) {
    run(rt, ISSUER, 1).await;
    run(rt, SETUP, 2).await;
    check(rt, "setup-ok", Expr::GBool(true)).await;
}

// Compare every checkpoint, not only the terminal root. Replay the exact
// COMM trace against the preceding base and require trace exhaustion.
async fn replay_history(rt: &RhoRuntime, replay: &ReplayRhoRuntime, history: &[&str]) {
    let mut base = empty_root_hash_value();
    for (i, term) in history.iter().enumerate() {
        let rand = seed(40 + u8::try_from(i).unwrap());
        rt.reset(base.clone()).await.unwrap();
        let result = rt.evaluate(term, &rand).await.unwrap();
        assert!(result.succeeded(), "play step {i}: {:?}", result.errors);
        let cp = rt.create_checkpoint().await.unwrap();
        replay.reset(base).await.unwrap();
        replay.rig(cp.log.clone()).await;
        let result = replay.evaluate(term, &rand).await.unwrap();
        assert!(result.succeeded(), "replay step {i}: {:?}", result.errors);
        replay.check_replay_data().await.expect("recorded COMM trace exhausted");
        let rp = replay.create_checkpoint().await.unwrap();
        assert_eq!(cp.root, rp.root, "checkpoint {i}");
        base = cp.root;
    }
    rt.reset(base).await.unwrap();
}

#[tokio::test]
async fn replay_competing_deposits_and_retry_at_every_checkpoint() {
    let (rt, replay) = build_runtime_pair().await;
    replay_history(&rt, &replay, &[ISSUER, SETUP, COMPETE, RETRY]).await;
    check(&rt, "one-winner", Expr::GBool(true)).await;
    check(&rt, "retry-ok", Expr::GBool(false)).await;
    check(&rt, "retry-live", Expr::GBool(false)).await;
    check(&rt, "retry-total", Expr::GInt(10)).await;
}

#[tokio::test]
async fn replay_refusal_preserves_payment_at_every_checkpoint() {
    let (rt, replay) = build_runtime_pair().await;
    replay_history(&rt, &replay, &[ISSUER, SETUP, REFUSAL]).await;
    check(&rt, "refused", Expr::GBool(false)).await;
    check(&rt, "still-live", Expr::GBool(true)).await;
    check(&rt, "valid-deposit", Expr::GBool(true)).await;
    check(&rt, "source", Expr::GInt(7)).await;
    check(&rt, "dest", Expr::GInt(3)).await;
}

#[tokio::test]
async fn replay_supply_bound_at_every_checkpoint() {
    let (rt, replay) = build_runtime_pair().await;
    replay_history(&rt, &replay, &[ISSUER, SETUP, BOUND]).await;
    check(&rt, "bound-one-winner", Expr::GBool(true)).await;
    check(&rt, "bound-total", Expr::GInt(i64::MAX)).await;
    check(&rt, "bound-supply", Expr::GInt(i64::MAX)).await;
}

#[tokio::test]
async fn explicit_soft_revert_restores_issuer_and_fixture_then_reexecution_succeeds() {
    let (rt, _) = build_runtime_pair().await;
    setup(&rt).await;
    let before = rt.create_checkpoint().await.unwrap().root;
    rt.reset(before.clone()).await.unwrap();
    let fixture = data(&rt, "prototype-fixture").await;
    assert_eq!(fixture.len(), 1);
    let soft = rt.create_soft_checkpoint().await;
    run(&rt, COMPETE, 3).await;
    check(&rt, "one-winner", Expr::GBool(true)).await;
    check(&rt, "total", Expr::GInt(10)).await;
    assert!(data(&rt, "prototype-fixture").await.is_empty());
    rt.revert_to_soft_checkpoint(soft).await.unwrap();
    assert_eq!(data(&rt, "prototype-fixture").await, fixture);
    for name in ["one-winner", "total", "live", "supply", "prototype-spent"] {
        assert!(data(&rt, name).await.is_empty(), "{name}");
    }
    assert_eq!(rt.create_checkpoint().await.unwrap().root, before);
    rt.reset(before).await.unwrap();
    run(&rt, COMPETE, 4).await;
    check(&rt, "one-winner", Expr::GBool(true)).await;
    check(&rt, "total", Expr::GInt(10)).await;
    check(&rt, "live", Expr::GBool(false)).await;
}

#[tokio::test]
async fn discarded_reply_recovers_payment_lifecycle_and_balances() {
    let (rt, replay) = build_runtime_pair().await;
    replay_history(&rt, &replay, &[ISSUER, SETUP, WITHDRAW, DEPOSIT, OBSERVE, RETRY]).await;
    // Abstraction on this fixed fixture: before deposit, live right is the
    // single known 3-unit withdrawal; after deposit, it is absent.
    check(&rt, "refine-before-a", Expr::GInt(7)).await;
    check(&rt, "refine-before-b", Expr::GInt(0)).await;
    check(&rt, "refine-before-live", Expr::GBool(true)).await;
    check(&rt, "refine-before-supply", Expr::GInt(10)).await;
    check(&rt, "refine-deposit-returned", Expr::GBool(true)).await;
    check(&rt, "refine-after-a", Expr::GInt(7)).await;
    check(&rt, "refine-after-b", Expr::GInt(3)).await;
    check(&rt, "refine-after-live", Expr::GBool(false)).await;
    check(&rt, "refine-after-supply", Expr::GInt(10)).await;
    check(&rt, "retry-ok", Expr::GBool(false)).await;
    check(&rt, "retry-live", Expr::GBool(false)).await;
    check(&rt, "retry-total", Expr::GInt(10)).await;
}
