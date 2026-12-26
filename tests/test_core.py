from proof_goal_tactic import Fact, Goal, ProofState, evaluate, grind

def test_evaluate_arithmetic():
    assert evaluate("2 + 3 * 4", {}) == 14

def test_evaluate_with_facts():
    assert evaluate("x + 1", {"x": 4}) == 5

def test_evaluate_unknown_name():
    try:
        evaluate("y + 1", {}); assert False
    except ValueError as exc:
        assert "unknown name" in str(exc)

def test_evaluate_division_by_zero():
    try:
        evaluate("10 // 0", {}); assert False
    except ValueError as exc:
        assert "zero" in str(exc)

def test_grind_closes_plain_arithmetic():
    assert grind(Goal("g", "2 + 3", "5"), []).proved

def test_grind_closes_with_facts():
    assert grind(Goal("g", "x + 1", "5"), [Fact("x", 4)]).proved

def test_grind_closes_equality_both_sides():
    assert grind(Goal("g", "x + x", "2 * x"), [Fact("x", 7)]).proved

def test_grind_false_goal_becomes_hole():
    r = grind(Goal("g", "2 + 2", "5"), [])
    assert not r.proved and "false equality" in r.hole.reason

def test_grind_unknown_name_becomes_hole():
    r = grind(Goal("g", "y", "1"), [])
    assert not r.proved and "unknown name" in r.hole.reason

def test_grind_div_zero_becomes_hole():
    r = grind(Goal("g", "10 % 0", "0"), [])
    assert not r.proved and "zero" in r.hole.reason

def test_grind_records_steps():
    r = grind(Goal("g", "x + 1", "5"), [Fact("x", 4)])
    assert any("known facts" in s for s in r.steps)
    assert any("goal closed" in s for s in r.steps)

def test_goal_statement():
    assert Goal("g", "x", "1").statement == "x == 1"

def test_state_grind_all_mixed():
    s = ProofState().add_fact("x", 3)
    s.add_goal("a", "x + 2", "5").add_goal("b", "x + 2", "6")
    proved, holes = s.grind_all()
    assert proved == ["a"] and len(holes) == 1 and holes[0].goal.name == "b"

def test_state_complete_when_all_close():
    s = ProofState().add_fact("x", 3).add_goal("a", "x * 2", "6")
    assert s.complete

def test_state_incomplete_with_hole():
    s = ProofState().add_goal("a", "1", "2")
    assert not s.complete

def test_hole_report_names_goal_and_reason():
    s = ProofState().add_goal("open_one", "z + 1", "2")
    report = s.report_holes()
    assert len(report) == 1 and "open_one" in report[0] and "unknown name" in report[0]

def test_hole_report_empty_when_complete():
    s = ProofState().add_goal("a", "3", "3")
    assert s.report_holes() == []

def test_later_fact_closes_earlier_hole():
    s = ProofState().add_goal("a", "x + 1", "5")
    assert not s.complete
    s.add_fact("x", 4)
    assert s.complete

def test_negative_and_modulo():
    assert grind(Goal("g", "-3 + 10 % 4", "-1"), []).proved

def test_unsupported_expression_is_hole_not_crash():
    r = grind(Goal("g", "len('abc')", "3"), [])
    assert not r.proved and r.hole is not None
