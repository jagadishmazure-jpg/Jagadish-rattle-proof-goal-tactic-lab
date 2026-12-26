"""Evaluation gate. By Aventure Cloud. Prints PASS only if every check holds."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from proof_goal_tactic import Fact, Goal, ProofState, grind

def main():
    state = ProofState().add_fact("x", 4)
    state.add_goal("a", "x + 1", "5").add_goal("b", "y", "1")
    proved, holes = state.grind_all()
    checks = [
        ("arithmetic closes", grind(Goal("g", "2 + 3", "5"), []).proved),
        ("facts substitute", grind(Goal("g", "x + 1", "5"), [Fact("x", 4)]).proved),
        ("false goal is hole", not grind(Goal("g", "1", "2"), []).proved),
        ("unknown name is hole", not grind(Goal("g", "y", "1"), []).proved),
        ("mixed state splits", proved == ["a"] and len(holes) == 1),
        ("holes reported", len(state.report_holes()) == 1),
        ("complete state", ProofState().add_goal("a", "3", "3").complete),
    ]
    for name, ok in checks:
        print(("ok  " if ok else "FAIL"), name)
    if all(ok for _, ok in checks):
        print("PASS"); return 0
    print("FAIL"); return 1

if __name__ == "__main__":
    raise SystemExit(main())
