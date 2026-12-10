# ERTP #758 — sibling merge witness

Pinned upstream c9465acd20c5dd1557fe1106336fb1ae4f2ecd9e, bucketed candidate
from 7585b86083d7433ede9c944eaa21673a1621be1e; parent evidence 4678679.

Two independent in-memory runtime managers and DAG/block stores. The exact
bucketed contract is installed with the already-qualified fixture publication
substitution (no business logic modification). A common ancestor creates
one unit-test kit, two purses, and one payment of seven units. Two concurrent
sibling blocks each deposit that payment into a different purse. Each sibling
must succeed against its own common pre-state; each branch's observations
must show precisely its own seven-unit credit. Insert the same sibling set in
opposite orders and exercise production BlockIndex and MergeScope::merge.
The process-global index cache is pruned before each merge. The witness requires
one user deploy rejection, merged balance sum seven, exactly one credited
purse, consumed payment, identical root and rejection set across replicas.
No real accounts or network transactions are used.

This is a bounded synthetic DAG/merge witness, not a live N-validator
network, full signed-block admission, advancing consensus finality,
or proof of all possible concurrent schedules. The test uses explicit
merge scope, synthetic block metadata and direct post-root observation.
It does not claim both disjoint transfers can merge, nor complete
runtime refinement. A failed test is a finding, not a waived obligation.

Dedicated branch and workflow avoid repeating the earlier growth benchmark.
The final integrated candidate still requires a full qualification.
