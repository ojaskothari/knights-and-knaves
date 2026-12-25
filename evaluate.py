"""Score saved test answers against the answer key. Free: no API calls.

    python evaluate.py answers.jsonl

The first runs used the same puzzles with other names, so for those add the old set:

    python evaluate.py results/test_before.jsonl results/puzzles_1.5b
"""

import json
import sys
from pathlib import Path

from answers import parse_answer



def evaluate(puzzles, answers):
    """Return the scores for each puzzle size, and for all puzzles together.

    When a puzzle was tried several times, its tries are averaged, so every
    puzzle counts once.
    """
    tries = {}
    for row in answers:
        tries.setdefault(row["id"].split("#")[0], []).append(row)

    per_puzzle = []
    for name, group in tries.items():
        puzzle = puzzles[name]
        parsed = [parse_answer(row["answer"], puzzle["names"]) for row in group]
        per_puzzle.append({
            "n_people": puzzle["n_people"],
            "accuracy": sum(p == puzzle["solution"] for p in parsed) / len(group),
            "readable": sum(p is not None for p in parsed) / len(group),
            "cut_off": sum(not row["finished"] for row in group) / len(group),
        })

    def summarize(group):
        n = len(group)
        mean = {k: sum(p[k] for p in group) / n for k in ("accuracy", "readable", "cut_off")}
        variance = sum((p["accuracy"] - mean["accuracy"]) ** 2 for p in group) / max(n - 1, 1)
        readable = mean["readable"]
        return {
            "puzzles": n, **mean,
            "margin": 1.96 * (variance / n) ** 0.5,
            # Separates better logic from merely clearer final answers.
            "accuracy_if_readable": mean["accuracy"] / readable if readable else 0.0,
        }

    sizes = sorted({p["n_people"] for p in per_puzzle})
    result = {f"{n} people": summarize([p for p in per_puzzle if p["n_people"] == n]) for n in sizes}
    result["all"] = summarize(per_puzzle)
    return result


def main():
    folder = Path(sys.argv[2] if len(sys.argv) > 2 else "data")
    puzzles = {
        row["id"]: row for name in ("test", "dev")
        for row in map(json.loads, (folder / f"{name}.jsonl").read_text().splitlines())
    }
    answers = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    print(f"{len({row['id'].split('#')[0] for row in answers})} puzzles answered\n")
    print(f"{'':10}{'puzzles':>8}{'accuracy':>16}{'readable':>10}{'right if readable':>19}{'cut off':>9}")
    for name, r in evaluate(puzzles, answers).items():
        accuracy = f"{r['accuracy']:.1%} ±{r['margin'] * 100:.1f}"
        print(f"{name:10}{r['puzzles']:>8}{accuracy:>16}{r['readable']:>10.0%}"
              f"{r['accuracy_if_readable']:>19.1%}{r['cut_off']:>9.0%}")


if __name__ == "__main__":
    main()
