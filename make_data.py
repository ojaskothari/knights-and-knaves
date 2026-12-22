"""Build the fixed puzzle sets: python make_data.py

No logical structure appears in more than one split, so a test puzzle is never
a training puzzle with the names changed.

    test   final evaluation only
    dev    checking the judge before training
    train  RLAIF training (2-3 people; 4-person puzzles are kept unseen)
"""

import json
import random
from itertools import cycle, islice, product
from pathlib import Path

from puzzles import make_puzzle, possible_statements, random_statements, solve, structure

SEED = 42
DATA_DIR = Path(__file__).parent / "data"

# Unique structures per split. Only 63 two-person structures exist in total.
UNIQUE = {
    "test": {2: 20, 3: 200, 4: 200},
    "dev": {2: 10, 3: 50, 4: 40},
    "train": {2: 33, 3: 1200},
}
# Training may show a two-person structure again under new names.
TRAIN_TWO_PERSON_TOTAL = 300


def assign_two_person_structures(rng):
    """Deal the 63 two-person structures out to the splits at random.

    Filling one split after another would give the first the common structures
    and leave training with odd leftovers.
    """
    pairs = product(possible_statements(0, 2), possible_statements(1, 2))
    keys = sorted({structure(p) for p in pairs if len(solve(p)) == 1}, key=repr)
    rng.shuffle(keys)
    return {split: {keys.pop() for _ in range(counts[2])} for split, counts in UNIQUE.items()}


def repeat_balanced(chosen, total):
    """Repeat two-person puzzles so 1/4 have no knights, 1/2 one and 1/4 two.

    Those are the odds of assigning roles by coin flip. Without this, "both
    knights" is the answer far too often and is worth guessing blindly.
    """
    by_knights = {k: cycle([s for s in chosen if sum(solve(s)[0]) == k]) for k in (0, 1, 2)}
    return [next(by_knights[k]) for k in islice(cycle([0, 1, 2, 1]), total)]


def build(seed=SEED):
    rng = random.Random(seed)
    two_person = assign_two_person_structures(rng)
    used = set()
    splits = {}
    for split, counts in UNIQUE.items():
        rows = []
        for n, count in counts.items():
            chosen = []
            while len(chosen) < count:
                statements = random_statements(n, rng)
                key = structure(statements)
                if key not in used and (n > 2 or key in two_person[split]):
                    used.add(key)
                    chosen.append(statements)
            if (split, n) == ("train", 2):
                chosen = repeat_balanced(chosen, TRAIN_TWO_PERSON_TOTAL)
            rows += [make_puzzle(statements, rng) for statements in chosen]
        rng.shuffle(rows)
        splits[split] = [{"id": f"{split}-{i:04d}", **row} for i, row in enumerate(rows)]
    return splits


def main():
    DATA_DIR.mkdir(exist_ok=True)
    for split, rows in build().items():
        path = DATA_DIR / f"{split}.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        sizes = {n: sum(r["n_people"] == n for r in rows) for n in (2, 3, 4)}
        print(f"{path.name}: {len(rows)} puzzles, by number of people: {sizes}")


if __name__ == "__main__":
    main()
