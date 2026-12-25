"""Generate and solve Knights & Knaves puzzles. Standard library only.

A statement is a tuple whose first item is its kind. People are stored as
indexes, so a puzzle's logic is separate from the names it is shown with:

    ("is", x, role)            "Ben is a knave."
    ("same", x, y)             "Ben and I are the same type."
    ("different", x, y)        "Ben and I are different types."
    ("both", x, y, role)       "Ben and I are both knights."
    ("at_least", x, y, role)   "At least one of Ben and me is a knave."
    ("if", x, role, y, role)   "If Ben is a knight, then I am a knave."

Roles are booleans: True = knight, False = knave.
"""

import random
from itertools import combinations, permutations, product

NAMES = [
    "Ava", "Ojas", "Kobe", "Arnav", "Eileen", "Finn", "Grace", "Hugo", "Iris", "Jack",
    "Kira", "Leo", "Mia", "James", "Bob", "Paul", "Quinn", "Rosa", "Sam", "Tara",
]
ROLES = (True, False)


def role_name(role):
    return "knight" if role else "knave"


def is_true(statement, roles):
    """Is this statement true when people have these roles?"""
    kind, *args = statement
    if kind == "is":
        x, role = args
        return roles[x] == role
    if kind == "same":
        x, y = args
        return roles[x] == roles[y]
    if kind == "different":
        x, y = args
        return roles[x] != roles[y]
    if kind == "both":
        x, y, role = args
        return roles[x] == role and roles[y] == role
    if kind == "at_least":
        x, y, role = args
        return roles[x] == role or roles[y] == role
    if kind == "if":
        x, x_role, y, y_role = args
        return roles[x] != x_role or roles[y] == y_role
    raise ValueError(f"unknown statement kind: {kind}")


def solve(statements):
    """Try every role combination and return all that work.

    A combination works when each knight's statement is true and each knave's
    statement is false.
    """
    return [
        roles
        for roles in product(ROLES, repeat=len(statements))
        if all(is_true(s, roles) == roles[i] for i, s in enumerate(statements))
    ]


def possible_statements(speaker, n):
    """Every statement this speaker could make in an n-person puzzle."""
    result = [("is", x, role) for x in range(n) if x != speaker for role in ROLES]
    for x, y in combinations(range(n), 2):
        result += [("same", x, y), ("different", x, y)]
        result += [(kind, x, y, role) for kind in ("both", "at_least") for role in ROLES]
    for x, y in permutations(range(n), 2):
        result += [("if", x, a, y, b) for a in ROLES for b in ROLES]
    return result


def _relabel(statement, new):
    kind, *args = statement
    if kind == "is":
        return (kind, new[args[0]], args[1])
    if kind == "if":
        x, a, y, b = args
        return (kind, new[x], a, new[y], b)
    x, y, *rest = args
    return (kind, *sorted((new[x], new[y])), *rest)


def structure(statements):
    """A key shared by puzzles that differ only in names or speaking order."""
    n = len(statements)
    versions = []
    for new in permutations(range(n)):
        version = [None] * n
        for speaker, statement in enumerate(statements):
            version[new[speaker]] = _relabel(statement, new)
        versions.append(tuple(version))
    return min(versions, key=repr)


def random_statements(n, rng):
    """Draw random statements until exactly one role combination works."""
    while True:
        roles = tuple(rng.choice(ROLES) for _ in range(n))
        statements = []
        for speaker in range(n):
            fits = [s for s in possible_statements(speaker, n) if is_true(s, roles) == roles[speaker]]
            # Choose the kind first, or the many "if" variants would dominate.
            kind = rng.choice(sorted({s[0] for s in fits}))
            statements.append(rng.choice([s for s in fits if s[0] == kind]))
        if len(solve(statements)) == 1:
            return tuple(statements)


def statement_text(statement, speaker, names):
    """Write a statement in English, from the speaker's point of view."""
    kind, *args = statement

    def person_is(x, role):
        return f"I am a {role_name(role)}" if x == speaker else f"{names[x]} is a {role_name(role)}"

    if kind == "is":
        return person_is(*args) + "."
    if kind == "if":
        x, a, y, b = args
        return f"If {person_is(x, a)}, then {person_is(y, b)}."

    x, y, *rest = args
    if x == speaker:
        x, y = y, x  # "Ben and I", not "I and Ben"
    pair = f"{names[x]} and " + ("I" if y == speaker else names[y])
    if kind == "same":
        return f"{pair} are the same type."
    if kind == "different":
        return f"{pair} are different types."
    if kind == "both":
        return f"{pair} are both {role_name(rest[0])}s."
    pair = f"{names[x]} and " + ("me" if y == speaker else names[y])
    return f"At least one of {pair} is a {role_name(rest[0])}."


def puzzle_text(statements, names):
    people = ", ".join(names[:-1]) + f" and {names[-1]}"
    lines = [
        "On an island, knights always tell the truth and knaves always lie. "
        f"You meet {len(names)} people: {people}.",
        "",
    ]
    lines += [f'{names[i]} says: "{statement_text(s, i, names)}"' for i, s in enumerate(statements)]
    return "\n".join(lines + ["", "Who is a knight and who is a knave?"])


def make_puzzle(statements, rng):
    """Attach random names and the answer key to a set of statements."""
    names = rng.sample(NAMES, len(statements))
    (roles,) = solve(statements)  # fails loudly unless there is exactly one solution
    return {
        "n_people": len(names),
        "names": names,
        "puzzle": puzzle_text(statements, names),
        "solution": {name: role_name(role) for name, role in zip(names, roles)},
        "statements": [list(s) for s in statements],
    }
