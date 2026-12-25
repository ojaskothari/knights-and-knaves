"""Write worked solutions that teach one method: try every case, check every statement.

    python lessons.py lessons.jsonl

The code works out each solution from the statements and never reads the saved
answer key. Only training puzzles are used: 2 and 3 people, never 4.
"""

import json
import sys
from itertools import product
from pathlib import Path

from puzzles import ROLES, is_true, role_name, statement_text

PUZZLES = Path("data/train.jsonl")


def explain(statement, roles, names):
    """Say why a statement is true or false when people have these roles."""
    kind, *args = statement

    def fact(x):
        return f"{names[x]} is a {role_name(roles[x])}"

    if kind == "is":
        return fact(args[0])
    if kind == "if":
        x, x_role, y, _ = args
        if roles[x] != x_role:
            return f'{fact(x)}, so the "if" part is false and the whole statement is true'
        return f'{fact(x)}, so the "if" part is true, and {fact(y)}'
    return f"{fact(args[0])} and {fact(args[1])}"


def write_solution(statements, names):
    """Check every combination of roles and return the full worked solution."""
    lines = ["A knight's statement must be true and a knave's must be false. The statements, using names:"]
    # speaker=None writes "Ava is a knave" instead of "I am a knave".
    lines += [f"- {names[i]}: {statement_text(s, None, names)}" for i, s in enumerate(statements)]
    lines += ["", "I will check every case."]
    fits = []
    for number, roles in enumerate(product(ROLES, repeat=len(names)), start=1):
        case = ", ".join(f"{name}={role_name(role)}" for name, role in zip(names, roles))
        lines += ["", f"Case {number}: {case}"]
        for speaker, statement in enumerate(statements):
            truth = is_true(statement, roles)
            works = truth == roles[speaker]
            lines.append(
                f"- {names[speaker]}'s statement: {explain(statement, roles, names)}. "
                f"{str(truth)}, from a {role_name(roles[speaker])}: {'fits' if works else 'contradiction'}."
            )
            if not works:
                break
        else:
            lines.append("Every statement fits.")
            fits.append((number, case))
    (number, case), = fits  # fails loudly unless exactly one case works
    return "\n".join(lines + ["", f"Only case {number} works.", f"Answer: {case}"])


def main():
    output = Path(sys.argv[1])
    rows = [json.loads(line) for line in PUZZLES.read_text().splitlines()]
    with output.open("w") as file:
        for row in rows:
            lesson = write_solution([tuple(s) for s in row["statements"]], row["names"])
            file.write(json.dumps({k: row[k] for k in ("id", "n_people", "names", "puzzle")} | {"lesson": lesson}) + "\n")
    print(f"{len(rows)} lessons saved to {output}")


if __name__ == "__main__":
    main()
