// Research overlay; tests benign, successfully issued payments only.
#[test]
fn research_762_amount_surface() {
    with_big_stack(async {
        let cases = [
            ("nat", r#"
new kitCh in {
  @ERTP!("makeIssuerKit", "Research", "nat", *kitCh) |
  for (@(brand, mint, issuer) <- kitCh) {
    new mathCh, purseCh in {
      @issuer!("getAmountMath", *mathCh) |
      @issuer!("makeEmptyPurse", *purseCh) |
      for (@(true, math) <- mathCh & @(true, purse) <- purseCh) {
        new eCh, aCh, balanceCh in {
          @math!("make", brand, 0, *eCh) |
          @math!("make", brand, 7, *aCh) |
          @purse!("getCurrentAmount", *balanceCh) |
          for (@r <- balanceCh) { @"empty-purse"!(r) } |
          for (@(true, e) <- eCh & @(true, a) <- aCh) {
            @"expected-empty"!((true, e)) |
            @"expected-value"!((true, a)) |
            new lCh, rCh, paymentCh in {
              @math!("add", e, a, *lCh) |
              @math!("add", a, e, *rCh) |
              for (@r <- lCh) { @"left-identity"!(r) } |
              for (@r <- rCh) { @"right-identity"!(r) } |
              @mint!("mintPayment", a, *paymentCh) |
              for (@(true, payment) <- paymentCh) {
                new result in {
                  @issuer!("getAmountOf", payment, *result) |
                  for (@r <- result) { @"issuer-amount"!(r) }
                }
              }
            }
          }
        }
      }
    }
  }
}
"#),
            ("set", r#"
new kitCh in {
  @ERTP!("makeIssuerKit", "Research", "set", *kitCh) |
  for (@(brand, mint, issuer) <- kitCh) {
    new mathCh, purseCh in {
      @issuer!("getAmountMath", *mathCh) |
      @issuer!("makeEmptyPurse", *purseCh) |
      for (@(true, math) <- mathCh & @(true, purse) <- purseCh) {
        new eCh, aCh, balanceCh in {
          @math!("make", brand, Set(), *eCh) |
          @math!("make", brand, Set("alpha"), *aCh) |
          @purse!("getCurrentAmount", *balanceCh) |
          for (@r <- balanceCh) { @"empty-purse"!(r) } |
          for (@(true, e) <- eCh & @(true, a) <- aCh) {
            @"expected-empty"!((true, e)) |
            @"expected-value"!((true, a)) |
            new lCh, rCh, paymentCh in {
              @math!("add", e, a, *lCh) |
              @math!("add", a, e, *rCh) |
              for (@r <- lCh) { @"left-identity"!(r) } |
              for (@r <- rCh) { @"right-identity"!(r) } |
              @mint!("mintPayment", a, *paymentCh) |
              for (@(true, payment) <- paymentCh) {
                new result in {
                  @issuer!("getAmountOf", payment, *result) |
                  for (@r <- result) { @"issuer-amount"!(r) }
                }
              }
            }
          }
        }
      }
    }
  }
}
"#),
            ("copyBag", r#"
new kitCh in {
  @ERTP!("makeIssuerKit", "Research", "copyBag", *kitCh) |
  for (@(brand, mint, issuer) <- kitCh) {
    new mathCh, purseCh in {
      @issuer!("getAmountMath", *mathCh) |
      @issuer!("makeEmptyPurse", *purseCh) |
      for (@(true, math) <- mathCh & @(true, purse) <- purseCh) {
        new eCh, aCh, balanceCh in {
          @math!("make", brand, {}, *eCh) |
          @math!("make", brand, {"alpha": 2}, *aCh) |
          @purse!("getCurrentAmount", *balanceCh) |
          for (@r <- balanceCh) { @"empty-purse"!(r) } |
          for (@(true, e) <- eCh & @(true, a) <- aCh) {
            @"expected-empty"!((true, e)) |
            @"expected-value"!((true, a)) |
            new lCh, rCh, paymentCh in {
              @math!("add", e, a, *lCh) |
              @math!("add", a, e, *rCh) |
              for (@r <- lCh) { @"left-identity"!(r) } |
              for (@r <- rCh) { @"right-identity"!(r) } |
              @mint!("mintPayment", a, *paymentCh) |
              for (@(true, payment) <- paymentCh) {
                new result in {
                  @issuer!("getAmountOf", payment, *result) |
                  for (@r <- result) { @"issuer-amount"!(r) }
                }
              }
            }
          }
        }
      }
    }
  }
}
"#),
        ];
        for (kind, body) in cases {
            let rm = play(&[body]).await;
            let amount = value(&rm, "expected-value").await;
            assert_eq!(value(&rm, "left-identity").await, amount, "{kind}: left identity");
            assert_eq!(value(&rm, "right-identity").await, amount, "{kind}: right identity");
            match kind {
                "nat" => {
                    assert_eq!(answered_number(&rm, "empty-purse").await, 0);
                    assert_eq!(answered_number(&rm, "issuer-amount").await, 7);
                }
                "set" => {
                    assert!(answered_set(&rm, "empty-purse").await.1.is_empty());
                    assert_eq!(answered_set(&rm, "issuer-amount").await.1, vec!["alpha".to_string()]);
                    assert_eq!(value(&rm, "issuer-amount").await, amount);
                    assert_eq!(value(&rm, "empty-purse").await, value(&rm, "expected-empty").await);
                }
                "copyBag" => {
                    assert!(answered_bag(&rm, "empty-purse").await.1.is_empty());
                    assert_eq!(answered_bag(&rm, "issuer-amount").await.1,
                               BTreeMap::from([("alpha".to_string(), 2_i64)]));
                    assert_eq!(value(&rm, "issuer-amount").await, amount);
                    assert_eq!(value(&rm, "empty-purse").await, value(&rm, "expected-empty").await);
                }
                _ => unreachable!(),
            }
            println!("research amount surface: {kind}: passed");
        }
    });
}
