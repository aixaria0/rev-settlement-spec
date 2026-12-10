"""Generate an isolated Nat payment-sharding experiment; no REV changes."""
from pathlib import Path
import sys
from difflib import unified_diff
p=Path(sys.argv[1]); a=p.read_text()
start=a.index('  // Candidate #758: a private, single-brand Nat ledger.')
end=a.index('  /// Burn a payment through its ledger token.',start)
body=r'''  // Experimental #758: retain one serializing issuer state cell and partition
  // payment records into sixteen private buckets. Native REV is unchanged.
  contract internalNatBackend(@brand, @auth, ret) = {
    new backend, state, buckets, route, burnPayment,
        hash(`rho:crypto:blake2b256Hash`) in {
      state!((0, {})) |
__BUCKETS__
      contract route(@holder, reply) = {
        new h in {
          hash!(holder.toByteArray(), *h) |
          for (@digest <- h) { reply!(digest.nth(0) % 16) }
        }
      } |
      contract backend(@"makePurse", @b, reply) = {
        if (b == brand) {
          new purse in {
            for (@(s, ps) <- state) {
              state!((s, ps.set(*purse, 0))) |
              reply!((true, *purse))
            }
          }
        } else { reply!((false, "unknown brand")) }
      } |
      contract backend(@"balance", @b, @holder, reply) = {
        if (b == brand) {
          new r in {
            route!(holder, *r) |
            for (@idx <- r) {
              for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                if (ps.contains(holder)) { reply!((true, ps.get(holder))) }
                else {
                  if (qs.contains(holder)) { reply!((true, qs.get(holder))) }
                  else {
                    if (spent.contains(holder)) { reply!((true, 0)) }
                    else { reply!((false, "no such holding")) }
                  }
                }
              }
            }
          }
        } else { reply!((false, "unknown brand")) }
      } |
      contract backend(@"mint", @b, @a, @value, reply) = {
        if (b == brand && a == auth) {
          match value {
            Int => {
              if (value >= 0) {
                new payment, r in {
                  route!(*payment, *r) |
                  for (@idx <- r) {
                    for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                      if (value <= 9223372036854775807 - s) {
                        state!((s + value, ps)) |
                        @(*buckets, idx)!((qs.set(*payment, value), spent)) |
                        reply!((true, *payment))
                      } else {
                        state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                        reply!((false, "aggregate supply limit exceeded"))
                      }
                    }
                  }
                }
              } else { reply!((false, "an amount is not negative")) }
            }
            _ => reply!((false, "an amount's value is an Int"))
          }
        } else { reply!((false, "unknown brand or authority")) }
      } |
      contract backend(@"withdraw", @b, @a, @purse, @value, reply) = {
        if (b == brand && a == auth) {
          match value {
            Int => {
              if (value >= 0) {
                new payment, r in {
                  route!(*payment, *r) |
                  for (@idx <- r) {
                    for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                      if (ps.contains(purse)) {
                        if (value <= ps.get(purse)) {
                          state!((s, ps.set(purse, ps.get(purse) - value))) |
                          @(*buckets, idx)!((qs.set(*payment, value), spent)) |
                          reply!((true, *payment))
                        } else {
                          state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                          reply!((false, "insufficient funds"))
                        }
                      } else {
                        state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                        reply!((false, "no such holding"))
                      }
                    }
                  }
                }
              } else { reply!((false, "an amount is not negative")) }
            }
            _ => reply!((false, "an amount's value is an Int"))
          }
        } else { reply!((false, "unknown brand or authority")) }
      } |
      contract backend(@"deposit", @b, @purse, @payment, reply) = {
        if (b == brand) {
          new r in {
            route!(payment, *r) |
            for (@idx <- r) {
              for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                if (qs.contains(payment)) {
                  if (ps.contains(purse)) {
                    match (ps.get(purse) + qs.get(payment)) {
                      total => {
                        match total {
                          Int => {
                            state!((s, ps.set(purse, total))) |
                            @(*buckets, idx)!((qs.delete(payment), spent.set(payment, true))) |
                            reply!((true, total))
                          }
                          _ => {
                            state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                            reply!((false, "the sum is larger than an amount can hold"))
                          }
                        }
                      }
                    }
                  } else {
                    state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                    reply!((false, "no such holding"))
                  }
                } else {
                  state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                  if (spent.contains(payment)) {
                    reply!((false, "that payment has already been deposited"))
                  } else { reply!((false, "no such payment")) }
                }
              }
            }
          }
        } else { reply!((false, "unknown brand")) }
      } |
      contract backend(@"isLive", @b, @payment, reply) = {
        if (b == brand) {
          new r in {
            route!(payment, *r) |
            for (@idx <- r) {
              for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                reply!((true, qs.contains(payment)))
              }
            }
          }
        } else { reply!((true, false)) }
      } |
      contract backend(@"burn", @b, @a, @payment, reply) = {
        burnPayment!(b, a, payment, Nil, *reply)
      } |
      contract backend(@"burn", @b, @a, @payment, @expected, reply) = {
        burnPayment!(b, a, payment, expected, *reply)
      } |
      contract burnPayment(@b, @a, @payment, @expected, reply) = {
        if (b == brand && a == auth) {
          new r in {
            route!(payment, *r) |
            for (@idx <- r) {
              for (@(s, ps) <- state & @(qs, spent) <- @(*buckets, idx)) {
                if (qs.contains(payment)) {
                  if (expected == Nil || expected == qs.get(payment)) {
                    state!((s - qs.get(payment), ps)) |
                    @(*buckets, idx)!((qs.delete(payment), spent.set(payment, true))) |
                    reply!((true, qs.get(payment)))
                  } else {
                    state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                    reply!((false, "the payment does not hold the expected amount"))
                  }
                } else {
                  state!((s, ps)) | @(*buckets, idx)!((qs, spent)) |
                  if (spent.contains(payment)) {
                    reply!((false, "that payment has already been consumed"))
                  } else { reply!((false, "no such payment")) }
                }
              }
            }
          }
        } else { reply!((false, "unknown brand or authority")) }
      } |
      ret!(*backend)
    }
  } |

'''
body=body.replace('__BUCKETS__','\n'.join('      @(*buckets, %d)!(({}, {})) |'%i for i in range(16)))
b=a[:start]+body+a[end:]
rel='casper/src/genesis/resources/ERTP.rho'
patch='diff --git a/'+rel+' b/'+rel+'\n'+''.join(unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
Path(sys.argv[2]).write_text(patch)
