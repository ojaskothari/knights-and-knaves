"""Build 4-person training puzzles for RLAIF: python make_train_4.py

Kept apart from make_data.py, so the original puzzle sets don't change. No puzzle
here has the same logic as a dev or test puzzle, even with different names, speaking
order or wording: statements are compared by when they are true.
"""

import json
import random
from itertools import permutations, product
from pathlib import Path

from puzzles import ROLES, is_true, make_puzzle, random_statements

DATA = Path(__file__).parent / "data"
SEED = 43
COUNT = 400


def meaning(statements):
    """A key shared by puzzles that mean the same thing."""
    n = len(statements)
    combos = list(product(ROLES, repeat=n))
    tables = [{roles: is_true(s, roles) for roles in combos} for s in statements]
    return min(
        # order[i] is the person who takes place i.
        tuple(tuple(tables[person][tuple(roles[order.index(j)] for j in range(n))] for roles in combos) for person in order)
        for order in permutations(range(n))
    )


def build(count=COUNT, seed=SEED):
    rng = random.Random(seed)
    used = {
        meaning([tuple(s) for s in row["statements"]])
        for name in ("dev", "test")
        for row in map(json.loads, (DATA / f"{name}.jsonl").read_text().splitlines())
        if row["n_people"] == 4
    }
    rows = []
    while len(rows) < count:
        statements = random_statements(4, rng)
        key = meaning(statements)
        if key not in used:
            used.add(key)
            rows.append({"id": f"train4-{len(rows):04d}", **make_puzzle(statements, rng)})
    return rows


def main():
    path = DATA / "train_4.jsonl"
    rows = build()
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    print(f"{path.name}: {len(rows)} puzzles")


if __name__ == "__main__":
    main()
