//! Lexical bootstrap candidate on an isolated, synthetic Rholang issuer.
//! The gate below is test-harness policy, NOT a Casper genesis admission patch.
mod common;

use common::build_runtime_pair;
use rchain_crypto::hash::blake2b512_random::Blake2b512Random;
use rchain_models::ast::{Expr, Par};
use rchain_models::par_ops::from_expr;
use rchain_models::sorted::SortedProc;
use rchain_rholang::runtime::RhoRuntime;
use rchain_rspace::history::history::empty_root_hash_value;

const BOOTSTRAP: &str = include_str!("rev_bootstrap/issuer.rho");
const CLIENT: &str = include_str!("rev_bootstrap/client.rho");

fn seed(n: u8) -> Blake2b512Random {
    Blake2b512Random::from_init(&[n; 32])
}
fn chan(name: &str) -> SortedProc {
    SortedProc::new(from_expr(Expr::GString(name.to_string())))
}
async fn data(rt: &RhoRuntime, name: &str) -> Vec<Par> {
    rt.get_data_par(&chan(name)).await.unwrap()
}
async fn check(rt: &RhoRuntime, name: &str, expected: Expr) {
    assert_eq!(data(rt, name).await, vec![from_expr(expected)], "{name}");
}

// Host-local fixture, deliberately not exposed to a deploy or Rholang term.
// It admits exactly one attempt for the compiled-in artifact. A failing
// evaluation or missing readiness witness is terminal for this fixture.
#[derive(Default)]
struct InstallGate {
    attempted: bool,
}
impl InstallGate {
    fn admit(&mut self, artifact: &str) -> Result<(), &'static str> {
        if self.attempted { return Err("installation already attempted"); }
        if artifact != BOOTSTRAP { return Err("artifact mismatch"); }
        self.attempted = true;
        Ok(())
    }
    async fn install(&mut self, rt: &RhoRuntime, artifact: &str) -> Result<(), String> {
        self.admit(artifact).map_err(str::to_string)?;
        let r = rt.evaluate(artifact, &seed(81)).await.map_err(|e| e.to_string())?;
        if !r.succeeded() { return Err(format!("bootstrap evaluation failed: {:?}", r.errors)); }
        if data(rt, "bootstrap-ready").await != vec![from_expr(Expr::GBool(true))] {
            return Err("missing or ambiguous bootstrap readiness witness".into());
        }
        if data(rt, "bootstrap-public").await.len() != 1 {
            return Err("missing or ambiguous issuer export".into());
        }
        Ok(())
    }
}

#[tokio::test]
async fn exact_artifact_fixture_gate_rejects_mismatch_and_repeat() {
    let (rt, _) = build_runtime_pair().await;
    let mut gate = InstallGate::default();
    assert!(gate.install(&rt, "Nil").await.is_err());
    assert!(data(&rt, "bootstrap-ready").await.is_empty());
    gate.install(&rt, BOOTSTRAP).await.expect("trusted fixture");
    assert!(gate.install(&rt, BOOTSTRAP).await.is_err());
    check(&rt, "bootstrap-ready", Expr::GBool(true)).await;
    assert_eq!(data(&rt, "bootstrap-public").await.len(), 1);
    assert!(data(&rt, "prototype-kit").await.is_empty());
}

#[tokio::test]
async fn lexical_install_play_replay_root_matches() {
    let (rt, replay) = build_runtime_pair().await;
    let mut gate = InstallGate::default();
    gate.install(&rt, BOOTSTRAP).await.unwrap();
    let cp = rt.create_checkpoint().await.unwrap();

    replay.reset(empty_root_hash_value()).await.unwrap();
    replay.rig(cp.log.clone()).await;
    let mut replay_gate = InstallGate::default();
    replay_gate.admit(BOOTSTRAP).unwrap();
    let result = replay.evaluate(BOOTSTRAP, &seed(81)).await.unwrap();
    assert!(result.succeeded(), "{:?}", result.errors);
    replay.check_replay_data().await.unwrap();
    let replay_cp = replay.create_checkpoint().await.unwrap();
    assert_eq!(cp.root, replay_cp.root);
}

#[tokio::test]
async fn public_facet_after_checkpoint_does_not_offer_mint() {
    let (rt, _) = build_runtime_pair().await;
    InstallGate::default().install(&rt, BOOTSTRAP).await.unwrap();
    let root = rt.create_checkpoint().await.unwrap().root;
    rt.reset(root).await.unwrap();
    check(&rt, "bootstrap-ready", Expr::GBool(true)).await;
    assert!(data(&rt, "prototype-kit").await.is_empty());
    let result = rt.evaluate(CLIENT, &seed(82)).await.unwrap();
    assert!(result.succeeded(), "{:?}", result.errors);
    check(&rt, "bootstrap-mint-exposed", Expr::GBool(false)).await;
    check(&rt, "bootstrap-client-supply", Expr::GInt(10)).await;
    check(&rt, "bootstrap-client-balance", Expr::GInt(0)).await;
}
