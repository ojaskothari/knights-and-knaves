"""Turn Claude's reasoning scores into training pairs: "this answer beats that one".

    python pairs.py results/rlaif/scored_right_answers.jsonl results/rlaif/pairs.jsonl
    python pairs.py results/rlaif/scored_right_answers.jsonl results/rlaif/pairs_coin_flip.jsonl --coin-flip

Both answers in a pair are right and are for the same puzzle, so an answer key
couldn't choose between them. Only Claude's score does. With --coin-flip the pairs
are the same but a coin picks the winner: the comparison without Claude's feedback.
"""

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

PUZZLES = Path("data/train.jsonl")
MIN_GAP = 2  # a 7 and an 8 are too close to call one better
MAX_PER_PATTERN = 15  # so a few common kinds of puzzle don't dominate


def logic_pattern(row):
    """What the puzzle says, ignoring names and who speaks first (two-person puzzles)."""
    def describe(statement, speaker):
        # In "both", "at_least", "same" and "different" both people are named, so order means nothing.
        kind, *args = statement
        if kind == "is":
            return (kind, args[0] == speaker, args[1])
        if kind == "if":
            return (kind, args[0] == speaker, args[1], args[2] == speaker, args[3])
        return (kind, *args[2:])

    return tuple(sorted(str(describe(s, i)) for i, s in enumerate(row["statements"])))


def make_pairs(scored, puzzles, min_gap=MIN_GAP, max_per_pattern=MAX_PER_PATTERN, seed=0):
    """Pair up answers to the same puzzle whose scores differ enough."""
    by_puzzle = defaultdict(list)
    for answer in scored:
        by_puzzle[answer["id"].split("#")[0]].append(answer)

    by_pattern = defaultdict(list)
    for puzzle_id, answers in by_puzzle.items():
        for better in answers:
            for worse in answers:
                if better["reasoning"] - worse["reasoning"] >= min_gap:
                    by_pattern[logic_pattern(puzzles[puzzle_id])].append({
                        "id": puzzle_id,
                        "chosen_id": better["id"], "rejected_id": worse["id"],
                        "chosen": better["answer"], "rejected": worse["answer"],
                        "chosen_score": better["reasoning"], "rejected_score": worse["reasoning"],
                    })

    rng = random.Random(seed)
    pairs = []
    for pattern in sorted(by_pattern):
        group = by_pattern[pattern]
        rng.shuffle(group)
        pairs += group[:max_per_pattern]
    rng.shuffle(pairs)
    return pairs


def flip_coins(pairs, seed=1):
    """Swap the winner and loser in a random half of the pairs."""
    swapped = set(random.Random(seed).sample(range(len(pairs)), len(pairs) // 2))
    return [
        {
            **pair,
            "chosen_id": pair["rejected_id"], "rejected_id": pair["chosen_id"],
            "chosen": pair["rejected"], "rejected": pair["chosen"],
            "chosen_score": pair["rejected_score"], "rejected_score": pair["chosen_score"],
        } if i in swapped else pair
        for i, pair in enumerate(pairs)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scored", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--coin-flip", action="store_true")
    args = parser.parse_args()

    puzzles = {row["id"]: row for row in map(json.loads, PUZZLES.read_text().splitlines())}
    pairs = make_pairs([json.loads(line) for line in args.scored.read_text().splitlines()], puzzles)
    if args.coin_flip:
        pairs = flip_coins(pairs)
    args.output.write_text("".join(json.dumps(pair) + "\n" for pair in pairs))

    def average(key):
        return sum(len(pair[key]) for pair in pairs) / len(pairs)

    print(f"{len(pairs)} pairs, {len({p['id'] for p in pairs})} puzzles, "
          f"{len({logic_pattern(puzzles[p['id']]) for p in pairs})} logic patterns")
    print("Right answers to these puzzles:", dict(Counter(", ".join(puzzles[p["id"]]["solution"].values()) for p in pairs)))
    print(f"Average length: winners {average('chosen'):.0f} characters, losers {average('rejected'):.0f}")


if __name__ == "__main__":
    main()
