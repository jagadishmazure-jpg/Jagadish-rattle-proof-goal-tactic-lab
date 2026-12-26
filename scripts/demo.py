"""Demo: goals, facts, grind and hole reporting. By Aventure Cloud."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from proof_goal_tactic import ProofState

def main():
    state = ProofState().add_fact("x", 4).add_fact("length", 10)
    state.add_goal("index_in_range", "x + 1", "5")
    state.add_goal("double_length", "length + length", "2 * length")
    state.add_goal("not_yet_known", "y + 1", "3")
    state.add_goal("plain_false", "2 + 2", "5")
    proved, holes = state.grind_all()
    for result in state.results:
        print(f"[{result.goal.name}] proved={result.proved}")
        for step in result.steps:
            print("   ", step)
    print("proved:", proved)
    for line in state.report_holes():
        print(line)
    print("complete:", state.complete)

if __name__ == "__main__":
    main()
