//! Read-only spike against the pinned upstream runtime. No production patch.
//! A synthetic host-injected name, not an actual REV reserve authority.
mod common;

use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::rholang::RhoType::{RhoByteArray, RhoName};
use rchain_models::sorted::SortedProc;
use rchain_rholang::normalizer::source_to_adt_with_env;
use rchain_rspace::history::history::empty_root_hash_value;
use std::collections::BTreeMap;

const URI: &str = "rho:research:rev:synthetic-probe";
const TERM: &str = r#"new cap(`rho:research:rev:synthetic-probe`) in { cap!(42) }"#;

fn seed() -> Blake2b512Random {
    Blake2b512Random::from_init(&[19u8; 32])
}
fn grant() -> (Par, BTreeMap<String, Par>) {
    let cap = RhoName::apply_bytes(vec![137u8; 32]);
    let env = BTreeMap::from([(URI.to_owned(), cap.clone())]);
    (cap, env)
}

#[test]
fn typed_name_is_not_byte_array() {
    let (cap, _) = grant();
    assert!(RhoName::unapply(&cap).is_some());
    assert!(RhoName::unapply(&RhoByteArray::apply(vec![137u8; 32])).is_none());
}

// Characterization, not a security acceptance test: fail if the observed
// normalizer behavior changes. An unused fresh-name binding captures the
// entire supplied environment in the normalized term at this source pin.
#[test]
fn characterize_unused_injection_capture() {
    let (cap, env) = grant();
    let par: Par = source_to_adt_with_env("new x in { x!(1) }", &env)
        .expect("normalize").into();
    assert_eq!(par.news.len(), 1);
    assert_eq!(par.news[0].injections.get(URI), Some(&cap));
    assert!(!par.news[0].uri.iter().any(|u| u == URI));
}

#[tokio::test]
async fn host_injection_play_replay() {
    let (cap, env) = grant();
    let (rt, replay) = build_runtime_pair().await;
    let rand = seed();
    let result = rt.evaluate_with_env(TERM, &env, &rand).await.expect("play");
    assert!(result.succeeded(), "{:?}", result.errors);
    let chan = SortedProc::new(cap);
    assert_eq!(rt.get_data_par(&chan).await.unwrap(), vec![from_expr(Expr::GInt(42))]);
    let cp = rt.create_checkpoint().await.unwrap();
    replay.reset(empty_root_hash_value()).await.unwrap();
    replay.rig(cp.log.clone()).await;
    let result = replay.evaluate_with_env(TERM, &env, &rand).await.expect("replay");
    assert!(result.succeeded(), "{:?}", result.errors);
    replay.check_replay_data().await.expect("trace matches");
    let replay_cp = replay.create_checkpoint().await.unwrap();
    assert_eq!(cp.root, replay_cp.root);
}

#[tokio::test]
async fn public_evaluation_has_no_synthetic_grant() {
    let (cap, _) = grant();
    let (rt, _) = build_runtime_pair().await;
    let result = rt.evaluate(TERM, &seed()).await;
    match result {
        Ok(value) => assert!(!value.succeeded(), "unexpected public grant"),
        Err(_) => {}
    }
    assert!(rt.get_data_par(&SortedProc::new(cap)).await.unwrap().is_empty());
}
