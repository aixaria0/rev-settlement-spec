# Negative controls

Run `python -m model.checker`. Breadth-first exploration returns a shortest
counterexample in each mutated transition graph: payout before debit, duplicate
credit, and compensation after successful redemption. These are defects in the
abstract mutant model, not observations of a production chain.
