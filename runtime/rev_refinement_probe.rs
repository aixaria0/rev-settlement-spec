//! Isolated real runtime tests with host-seeded synthetic holdings.
//! Not a public-deploy reachability or distributed merge proof.
mod common;
use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::rholang::RhoType::RhoName;
use rchain_models::sorted::SortedProc;
use rchain_rholang::native_state::{NativeSystemState, BrandKind, Amount};
use rchain_rholang::runtime::RhoRuntime;
use rchain_rholang::system_processes::{rev_brand, rev_reserve};
use rchain_shared::refined::NonNegI64;
use std::collections::BTreeMap;

const HOLDER: [u8;32] = [41;32];
const PAYEE: &str = "1111XuaDWqJtFmeR132nX6xY6rfMQrgNDjkmizUwDMRZzkvKmatY1";
fn n(v: i64) -> NonNegI64 { NonNegI64::try_from(v).unwrap() }
fn rand() -> Blake2b512Random { Blake2b512Random::from_init(&[29;32]) }
fn chan(s: &str) -> SortedProc { SortedProc::new(from_expr(Expr::GString(s.to_string()))) }
fn env() -> BTreeMap<String, Par> {
    BTreeMap::from([("rho:research:rev:holder".into(), RhoName::apply_bytes(HOLDER.to_vec()))])
}
async fn seed(rt: &RhoRuntime) -> NativeSystemState {
    let st = NativeSystemState::new(rt.native_store());
    st.ertp_register_brand(&rev_brand(), &[7;32], BrandKind::Nat).await.unwrap().unwrap();
    st.ertp_credit(&rev_brand(), &HOLDER, n(10)).await.unwrap().unwrap();
    st.set_vault_balance(&rev_reserve(), n(10));
    st.set_vault_balance(PAYEE, n(0));
    st
}
// Read the explicitly seeded holding by key, including after checkpoint/reset.
// This observes one holding, not a global supply enumeration.
async fn balances(st: &NativeSystemState) -> (i64,i64,i64) {
    let holding = st.ertp_holding(&rev_brand(), &HOLDER).await
        .expect("keyed holding read").expect("seeded holding exists");
    assert!(holding.live, "seeded purse must remain live");
    let Amount::Nat(amount) = holding.amount else { panic!("expected Nat holding") };
    (i64::from(st.vault_balance(&rev_reserve()).await.unwrap().unwrap()),
     i64::from(amount),
     i64::from(st.vault_balance(PAYEE).await.unwrap().unwrap_or(n(0))))
}

// Preserve the original observation limitation as an explicit regression test.
#[tokio::test]
async fn aggregate_reader_refuses_incomplete_history_but_keyed_read_works() {
    let (rt, _) = build_runtime_pair().await;
    let st = seed(&rt).await;
    assert_eq!(st.ertp_total_value(&rev_brand()).await.unwrap(), 10);
    let root = rt.create_checkpoint().await.unwrap().root;
    rt.reset(root).await.unwrap();
    let err = st.ertp_total_value(&rev_brand()).await
        .expect_err("must refuse incomplete enumeration");
    assert!(err.contains("base history") && err.contains("keyed-read only"), "{err}");
    assert_eq!(balances(&st).await, (10,10,0));
}
fn redeem(amount: i64, destination: &str) -> String {
    format!(r#"new L(`rho:rchain:ertp:ledger`), p(`rho:research:rev:holder`), ret in {{
      L!("revRedeem", *p, {amount}, "{destination}", *ret) |
      for (@(success, _) <- ret) {{ @"rev-probe-reply"!(success) }}
    }}"#)
}
#[tokio::test]
async fn actual_redeem_soft_revert_restores_both_layers() {
    let (rt, _) = build_runtime_pair().await;
    let st = seed(&rt).await;
    let before = rt.create_checkpoint().await.unwrap().root;
    // A hard checkpoint replaces the hot store. The block path resets the
    // runtime to the base root, reinstalling non-persisted system processes.
    rt.reset(before).await.expect("reset and reinstall system processes");
    assert_eq!(balances(&st).await, (10,10,0));
    let soft = rt.create_soft_checkpoint().await;
    let res = rt.evaluate_with_env(&redeem(4,PAYEE), &env(), &rand()).await.unwrap();
    assert!(res.succeeded(), "{:?}", res.errors);
    assert_eq!(rt.get_data_par(&chan("rev-probe-reply")).await.unwrap(),
        vec![from_expr(Expr::GBool(true))], "native redemption must actually reply");
    assert_eq!(balances(&st).await, (6,6,4));
    rt.revert_to_soft_checkpoint(soft).await.unwrap();
    assert_eq!(balances(&st).await,(10,10,0));
    assert!(rt.get_data_par(&chan("rev-probe-reply")).await.unwrap().is_empty());
    assert_eq!(rt.create_checkpoint().await.unwrap().root,before);
}
#[tokio::test]
async fn contract_refusal_is_successful_evaluation_without_payout() {
    let (rt, _) = build_runtime_pair().await;
    let st = seed(&rt).await;
    let res = rt.evaluate_with_env(&redeem(11,PAYEE), &env(), &rand()).await.unwrap();
    assert!(res.succeeded(), "{:?}", res.errors);
    assert_eq!(balances(&st).await,(10,10,0));
    assert_eq!(rt.get_data_par(&chan("rev-probe-reply")).await.unwrap(),
        vec![from_expr(Expr::GBool(false))]);
    let cp=rt.create_checkpoint().await.unwrap().root;
    rt.reset(cp).await.unwrap();
    assert_eq!(balances(&st).await,(10,10,0));
    assert_eq!(rt.get_data_par(&chan("rev-probe-reply")).await.unwrap(),
        vec![from_expr(Expr::GBool(false))]);
}
#[tokio::test]
async fn self_redemption_is_not_reserve_outflow() {
    let (rt, _) = build_runtime_pair().await;
    let st = seed(&rt).await;
    let res = rt.evaluate_with_env(&redeem(4,&rev_reserve()), &env(), &rand()).await.unwrap();
    assert!(res.succeeded(), "{:?}", res.errors);
    assert_eq!(rt.get_data_par(&chan("rev-probe-reply")).await.unwrap(),
        vec![from_expr(Expr::GBool(true))]);
    assert_eq!(balances(&st).await,(10,6,0));
}
#[tokio::test]
async fn split_native_effect_is_observable_before_explicit_revert() {
    let (rt, _) = build_runtime_pair().await;
    let st = seed(&rt).await;
    let before=rt.create_checkpoint().await.unwrap().root;
    let soft=rt.create_soft_checkpoint().await;
    // Deliberately split host calls, NOT an actual public revRedeem history.
    st.transfer_vault(&rev_reserve(), PAYEE, n(4)).await.unwrap().unwrap();
    assert_eq!(balances(&st).await,(6,10,4));
    assert!(st.ertp_debit(&rev_brand(), &HOLDER, n(11)).await.unwrap().is_err());
    assert_eq!(balances(&st).await,(6,10,4));
    rt.revert_to_soft_checkpoint(soft).await.unwrap();
    assert_eq!(balances(&st).await,(10,10,0));
    assert_eq!(rt.create_checkpoint().await.unwrap().root,before);
}
