"""Compare the judge's verdicts with the answer key, before any training.

    python check_judge.py           free: report on the verdicts saved so far
    python check_judge.py --grade   PAID: first grade answers that have no verdict

Add --groups to use the file with several attempts per puzzle, as in training.
Its ids look like "dev-0011#2": the puzzle, then the attempt.
"""

import argparse
import json
from pathlib import Path

from answers import is_correct
from judge import judge_many, make_client

PUZZLES = Path("results/puzzles_1.5b/dev.jsonl")  # the names used when these were answered
ANSWERS = Path("results/dev_answers.jsonl")
VERDICTS = Path("results/dev_verdicts.jsonl")
GROUP_ANSWERS = Path("results/dev_groups_2_people.jsonl")
GROUP_VERDICTS = Path("results/dev_groups_2_people_verdicts.jsonl")


def load(path):
    if not path.exists():
        return {}
    return {row["id"]: row for row in map(json.loads, path.read_text().splitlines())}


def puzzle_id(answer_id):
    return answer_id.split("#")[0]


def grade(puzzles, answers, limit=None, path=None):
    """Grade ungraded answers, saving often so paid verdicts are never lost."""
    path = path or VERDICTS
    done = load(path)
    todo = [i for i in answers if i not in done][:limit]
    client = make_client()
    for start in range(0, len(todo), 24):
        ids = todo[start : start + 24]
        results = judge_many(client, [(puzzles[puzzle_id(i)]["puzzle"], answers[i]["answer"]) for i in ids])
        with path.open("a") as file:
            for i, result in zip(ids, results):
                if result.verdict is None:
                    print(f"{i}: {result.error} (${result.cost:.5f}); run again to retry")
                    continue
                row = {"id": i, "score": result.score, "cost": result.cost, **result.verdict.model_dump()}
                file.write(json.dumps(row) + "\n")


def summarize(puzzles, answers, verdicts):
    """Count how the judge's verdicts line up with the key."""
    rows = []
    for i, verdict in verdicts.items():
        puzzle = puzzles[puzzle_id(i)]
        solution = puzzle["solution"]
        own = {person["name"]: person["role"] for person in verdict["own_solution"]}
        rows.append({
            "id": i,
            "n_people": puzzle["n_people"],
            "right": is_correct(answers[i]["answer"], solution),
            "approved": verdict["answer_correct"],
            "solved": own == solution,
            "score": verdict["score"],
            "reasoning": verdict["reasoning"],
        })
    return rows


def report(rows, cost):
    def count(label, hits, group):
        share = f"{len(hits) / len(group):.0%}" if group else "n/a"
        print(f"{label}: {len(hits)}/{len(group)} ({share})")

    right = [r for r in rows if r["right"]]
    wrong = [r for r in rows if not r["right"]]
    approved_wrong = [r for r in wrong if r["approved"]]
    rejected_right = [r for r in right if not r["approved"]]
    count("Student right, by the key      ", right, rows)
    count("Judge agrees with the key      ", [r for r in rows if r["right"] == r["approved"]], rows)
    count("Wrong answers the judge approved", approved_wrong, wrong)
    count("Right answers the judge rejected", rejected_right, right)
    count("Judge's own solution is right  ", [r for r in rows if r["solved"]], rows)
    for n in sorted({r["n_people"] for r in rows}):
        group = [r for r in rows if r["n_people"] == n]
        count(f"  agreement, {n} people", [r for r in group if r["right"] == r["approved"]], group)
    for label, group in (("right", right), ("wrong", wrong)):
        if group:
            print(f"Average score for {label} answers: {sum(r['score'] for r in group) / len(group):.2f}")
    print("Reasoning ratings (0-10):", sorted(r["reasoning"] for r in rows))
    count("Answers scoring exactly 0", [r for r in rows if r["score"] == 0], rows)
    print("Judge mistakes to read:", [r["id"] for r in approved_wrong + rejected_right])
    print(f"Cost: ${cost:.4f} total, ${cost / len(rows):.5f} per answer")


def report_groups(rows):
    """Show whether scores separate the attempts at each puzzle."""
    groups = {}
    for row in rows:
        groups.setdefault(puzzle_id(row["id"]), []).append(row)
    print("\nScores by puzzle (* = right by the key):")
    for name, group in groups.items():
        group.sort(key=lambda r: -r["score"])
        print(f"  {name}: " + "  ".join(f"{r['score']:.2f}{'*' if r['right'] else ' '}" for r in group))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--grade", action="store_true", help="make paid API calls")
    parser.add_argument("--limit", type=int, help="grade at most this many new answers")
    parser.add_argument("--groups", action="store_true", help="use several attempts per puzzle")
    args = parser.parse_args()
    answer_path, verdict_path = (GROUP_ANSWERS, GROUP_VERDICTS) if args.groups else (ANSWERS, VERDICTS)
    puzzles, answers = load(PUZZLES), load(answer_path)
    if args.grade:
        grade(puzzles, answers, args.limit, verdict_path)
    verdicts = load(verdict_path)
    if not verdicts:
        print(f"{len(answers)} answers, no verdicts yet. Use --grade to grade them (paid).")
        return
    rows = summarize(puzzles, answers, verdicts)
    report(rows, sum(v["cost"] for v in verdicts.values()))
    if args.groups:
        report_groups(rows)


if __name__ == "__main__":
    main()
