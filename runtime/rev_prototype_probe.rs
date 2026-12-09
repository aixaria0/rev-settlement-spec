//! Real Rholang execution of an isolated synthetic Nat issuer.
mod common;
use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::Expr;
use rchain_models::par_ops::from_expr;
use rchain_models::sorted::SortedProc;
use rchain_rholang::runtime::RhoRuntime;

const ISSUER: &str = include_str!("rev_prototype/issuer.rho");
const SETUP: &str = include_str!("rev_prototype/setup.rho");
const COMPETE: &str = include_str!("rev_prototype/compete.rho");
const RETRY: &str = include_str!("rev_prototype/retry.rho");
const REFUSAL: &str = include_str!("rev_prototype/refusal.rho");
const BOUND: &str = include_str!("rev_prototype/bound.rho");

fn seed(n: u8) -> Blake2b512Random { Blake2b512Random::from_init(&[n;32]) }
async fn run(rt: &RhoRuntime, term: &str, n: u8) {
    let result = rt.evaluate(term, &seed(n)).await.expect("evaluate prototype");
    assert!(result.succeeded(), "{:?}", result.errors);
}
async fn check(rt: &RhoRuntime, name: &str, want: Expr) {
    let chan = SortedProc::new(from_expr(Expr::GString(name.to_string())));
    assert_eq!(rt.get_data_par(&chan).await.unwrap(), vec![from_expr(want)], "{name}");
}
async fn setup(rt: &RhoRuntime) {
    run(rt, ISSUER, 1).await;
    run(rt, SETUP, 2).await;
    check(rt,"setup-ok",Expr::GBool(true)).await;
}
#[tokio::test]
async fn one_payment_two_competing_deposits_and_recovery() {
    let (rt,_) = build_runtime_pair().await;
    setup(&rt).await;
    run(&rt, COMPETE, 3).await;
    check(&rt,"one-winner",Expr::GBool(true)).await;
    check(&rt,"total",Expr::GInt(10)).await;
    check(&rt,"live",Expr::GBool(false)).await;
    check(&rt,"supply",Expr::GInt(10)).await;
    let root = rt.create_checkpoint().await.unwrap().root;
    rt.reset(root).await.unwrap();
    run(&rt, RETRY, 4).await;
    check(&rt,"retry-ok",Expr::GBool(false)).await;
    check(&rt,"retry-live",Expr::GBool(false)).await;
    check(&rt,"retry-total",Expr::GInt(10)).await;
}
#[tokio::test]
async fn refusal_preserves_right_until_valid_deposit() {
    let (rt,_) = build_runtime_pair().await;
    setup(&rt).await;
    run(&rt, REFUSAL, 5).await;
    check(&rt,"refused",Expr::GBool(false)).await;
    check(&rt,"still-live",Expr::GBool(true)).await;
    check(&rt,"valid-deposit",Expr::GBool(true)).await;
    check(&rt,"source",Expr::GInt(7)).await;
    check(&rt,"dest",Expr::GInt(3)).await;
}
#[tokio::test]
async fn competing_mints_respect_supply_limit() {
    let (rt,_) = build_runtime_pair().await;
    setup(&rt).await;
    run(&rt, BOUND, 6).await;
    check(&rt,"bound-one-winner",Expr::GBool(true)).await;
    check(&rt,"bound-total",Expr::GInt(i64::MAX)).await;
    check(&rt,"bound-supply",Expr::GInt(i64::MAX)).await;
}
