# Jagadish-rattle-proof-goal-tactic-lab

By Aventure Cloud

## Proof Goals and Tactics: Close What You Can, Report the Rest

An offline simulation of a proof state. Goals state what still has to be
shown, known facts record what is already established, and a grind-like
tactic tries arithmetic and equality reasoning automatically. Goals it
cannot close stay visible as named holes with plain reasons; nothing is
silently dropped.

All data is fictional and offline. Standard library only; no keys, no live
services, nothing is contacted or changed.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

## Layout

- `proof_goal_tactic/core.py` — goals, facts, grind-like tactic, hole reporting
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate (prints PASS only when every check holds)

## Honest limits

This is a simulation, not Rattle. The tactic only evaluates integer
arithmetic after substituting known facts; it does no symbolic reasoning,
handles no quantifiers, induction or data structures, and proves nothing
about real programs. A real verifier reasons about all inputs at once,
not one set of numbers. The value is the shape of the workflow: goals,
facts, automatic attempts, and honest hole reporting.
