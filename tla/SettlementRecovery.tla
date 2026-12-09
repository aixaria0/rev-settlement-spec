-------------------------- MODULE SettlementRecovery --------------------------
EXTENDS Integers, TLC

CONSTANT Mode

IDs == 1..2
Initial == 2
Amount(i) == IF i = 1 THEN 1 ELSE 2
VARIABLES r, s, wallet, phase, outcome, reply, paid, refunded, online
vars == <<r, s, wallet, phase, outcome, reply, paid, refunded, online>>

Init ==
    /\ r = Initial
    /\ s = Initial
    /\ wallet = [i \in IDs |-> 0]
    /\ phase = [i \in IDs |-> "unused"]
    /\ outcome = [i \in IDs |-> "none"]
    /\ reply = [i \in IDs |-> "none"]
    /\ paid = [i \in IDs |-> 0]
    /\ refunded = [i \in IDs |-> 0]
    /\ online = TRUE

Reserve(i) ==
    /\ online
    /\ phase[i] = "unused"
    /\ (s >= Amount(i) \/ (Mode = "stale_reserve" /\ Initial >= Amount(i)))
    /\ s' = s - Amount(i)
    /\ phase' = [phase EXCEPT ![i] = "pending"]
    /\ UNCHANGED <<r, wallet, outcome, reply, paid, refunded, online>>

NativePay(i) ==
    /\ phase[i] = "pending"
    /\ (outcome[i] = "none" \/ (Mode = "duplicate_native" /\ outcome[i] = "paid"))
    /\ r >= Amount(i)
    /\ r' = r - Amount(i)
    /\ wallet' = [wallet EXCEPT ![IF Mode = "wrong_destination" THEN 3-i ELSE i] = @ + Amount(i)]
    /\ outcome' = [outcome EXCEPT ![i] = "paid"]
    /\ paid' = [paid EXCEPT ![i] = @ + 1]
    /\ UNCHANGED <<s, phase, reply, refunded, online>>

NativeRefuse(i) ==
    /\ phase[i] = "pending"
    /\ outcome[i] = "none"
    /\ outcome' = [outcome EXCEPT ![i] = "refused"]
    /\ UNCHANGED <<r, s, wallet, phase, reply, paid, refunded, online>>

Observe(i) ==
    /\ online
    /\ phase[i] = "pending"
    /\ outcome[i] # "none"
    /\ reply' = [reply EXCEPT ![i] = outcome[i]]
    /\ UNCHANGED <<r, s, wallet, phase, outcome, paid, refunded, online>>

Lose(i) ==
    /\ online
    /\ reply[i] # "none"
    /\ reply' = [reply EXCEPT ![i] = "none"]
    /\ UNCHANGED <<r, s, wallet, phase, outcome, paid, refunded, online>>

Confirm(i) ==
    /\ online
    /\ phase[i] = "pending"
    /\ reply[i] = "paid"
    /\ phase' = [phase EXCEPT ![i] = "confirmed"]
    /\ reply' = [reply EXCEPT ![i] = "none"]
    /\ UNCHANGED <<r, s, wallet, outcome, paid, refunded, online>>

Restore(i) ==
    /\ online
    /\ phase[i] = "pending"
    /\ (reply[i] = "refused" \/ (Mode = "unknown_restore" /\ reply[i] = "none"))
    /\ s' = s + Amount(i)
    /\ phase' = [phase EXCEPT ![i] = "restored"]
    /\ refunded' = [refunded EXCEPT ![i] = @ + 1]
    /\ reply' = [reply EXCEPT ![i] = "none"]
    /\ UNCHANGED <<r, wallet, outcome, paid, online>>

Crash ==
    /\ online
    /\ online' = FALSE
    /\ reply' = [i \in IDs |-> "none"]
    /\ outcome' = IF Mode = "forget_outcome" THEN
          [i \in IDs |-> IF outcome[i] = "paid" THEN "none" ELSE outcome[i]]
          ELSE outcome
    /\ UNCHANGED <<r, s, wallet, phase, paid, refunded>>

Restart ==
    /\ ~online
    /\ online' = TRUE
    /\ UNCHANGED <<r, s, wallet, phase, outcome, reply, paid, refunded>>

Next ==
    \/ Crash
    \/ Restart
    \/ \E i \in IDs :
        \/ Reserve(i)
        \/ NativePay(i)
        \/ NativeRefuse(i)
        \/ Observe(i)
        \/ Lose(i)
        \/ Confirm(i)
        \/ Restore(i)

Spec == Init /\ [][Next]_vars

TypeOK ==
    /\ r \in Int
    /\ s \in Int
    /\ wallet \in [IDs -> Int]
    /\ phase \in [IDs -> {"unused", "pending", "confirmed", "restored"}]
    /\ outcome \in [IDs -> {"none", "paid", "refused"}]
    /\ reply \in [IDs -> {"none", "paid", "refused"}]
    /\ paid \in [IDs -> Nat]
    /\ refunded \in [IDs -> Nat]
    /\ online \in BOOLEAN

Nonnegative ==
    /\ r >= 0
    /\ s >= 0
    /\ \A i \in IDs : wallet[i] >= 0

Liability(i) == IF phase[i] = "pending" /\ outcome[i] # "paid" THEN Amount(i) ELSE 0
Backing == r = s + Liability(1) + Liability(2)
NativeConservation == r + wallet[1] + wallet[2] = Initial

OutcomeAccounting ==
    \A i \in IDs :
        /\ paid[i] = (IF outcome[i] = "paid" THEN 1 ELSE 0)
        /\ refunded[i] = (IF phase[i] = "restored" THEN 1 ELSE 0)
        /\ paid[i] + refunded[i] <= 1
        /\ (phase[i] = "restored" => outcome[i] = "refused")
        /\ (phase[i] = "confirmed" => outcome[i] = "paid")
        /\ (phase[i] = "unused" => outcome[i] = "none")

Debited(i) == IF phase[i] # "unused" /\ phase[i] # "restored" THEN Amount(i) ELSE 0
Binding ==
    /\ s = Initial - Debited(1) - Debited(2)
    /\ \A i \in IDs : wallet[i] = paid[i] * Amount(i)

ReplyAuthentic == \A i \in IDs : reply[i] # "none" => reply[i] = outcome[i]
OfflineVolatile == ~online => \A i \in IDs : reply[i] = "none"

=============================================================================
