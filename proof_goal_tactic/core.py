"""Proof goals, known facts and a grind-like tactic: offline simulation.

By Aventure Cloud. Fictional, standard library only, nothing is contacted.

Idea being simulated: a proof state holds goals (things still to show)
and known facts. A tactic such as grind tries arithmetic and equality
reasoning automatically. Goals it cannot close remain as reported holes:
visible, named, and never silently dropped.
"""
import ast
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Fact:
    """A known fact: name = integer value, learned earlier in the proof."""
    name: str
    value: int


@dataclass(frozen=True)
class Goal:
    """A goal: show lhs == rhs, where each side is an arithmetic expression."""
    name: str
    lhs: str
    rhs: str

    @property
    def statement(self):
        return f"{self.lhs} == {self.rhs}"


@dataclass(frozen=True)
class Hole:
    """An unclosed goal, reported with the reason it stayed open."""
    goal: Goal
    reason: str


@dataclass
class ProofResult:
    goal: Goal
    proved: bool
    steps: list = field(default_factory=list)
    hole: object = None


_OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b, ast.Mod: lambda a, b: a % b,
        ast.FloorDiv: lambda a, b: a // b}


def evaluate(expr, env):
    """Evaluate an integer arithmetic expression under known facts.

    Raises ValueError for unknown names, unsupported syntax, or
    division/modulo by zero: each becomes a reported hole, not a crash.
    """
    tree = ast.parse(expr, mode="eval")

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int) \
                and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            raise ValueError(f"unknown name {node.id!r}: no known fact")
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, (ast.Mod, ast.FloorDiv)) and right == 0:
                raise ValueError("division by zero in goal expression")
            return _OPS[type(node.op)](left, right)
        raise ValueError(f"unsupported expression: {expr!r}")

    return ev(tree)


def grind(goal, facts):
    """Grind-like tactic: substitute known facts, compute, compare.

    Closes the goal when both sides compute to the same integer.
    Otherwise returns a hole with a plain reason.
    """
    env = {f.name: f.value for f in facts}
    steps = [f"goal: {goal.statement}"]
    if env:
        steps.append("known facts: " + ", ".join(f"{k} = {v}" for k, v in sorted(env.items())))
    try:
        left = evaluate(goal.lhs, env)
        right = evaluate(goal.rhs, env)
    except ValueError as exc:
        steps.append(f"grind stuck: {exc}")
        return ProofResult(goal, False, steps, Hole(goal, str(exc)))
    steps.append(f"grind computes left = {left}, right = {right}")
    if left == right:
        steps.append("both sides equal: goal closed")
        return ProofResult(goal, True, steps, None)
    reason = f"false equality: {left} != {right}"
    steps.append(reason + ": goal stays open")
    return ProofResult(goal, False, steps, Hole(goal, reason))


@dataclass
class ProofState:
    """Goals plus known facts; tactics close goals or report holes."""
    facts: list = field(default_factory=list)
    goals: list = field(default_factory=list)
    results: list = field(default_factory=list)

    def add_fact(self, name, value):
        self.facts.append(Fact(name, value))
        return self

    def add_goal(self, name, lhs, rhs):
        self.goals.append(Goal(name, lhs, rhs))
        return self

    def grind_all(self):
        """Attempt every goal; return (proved names, holes)."""
        self.results = [grind(g, self.facts) for g in self.goals]
        proved = [r.goal.name for r in self.results if r.proved]
        holes = [r.hole for r in self.results if not r.proved]
        return proved, holes

    def report_holes(self):
        """Plain-text hole report; empty list means nothing is open."""
        _, holes = self.grind_all()
        return [f"HOLE {h.goal.name}: {h.goal.statement} -- {h.reason}" for h in holes]

    @property
    def complete(self):
        proved, holes = self.grind_all()
        return len(holes) == 0 and len(proved) == len(self.goals)
