"""Find a temperature that makes Qwen's attempts differ without breaking its logic. Free: no API calls.

    python variety.py write temperatures.jsonl --adapter lessons-final   # needs a GPU
    python variety.py report temperatures.jsonl

GRPO learns by comparing attempts at the same puzzle, so four identical attempts
teach nothing. The report uses the answer key, but only to measure: nothing is trained.
"""

import argparse
import json
import re
import time
from pathlib import Path

from answers import parse_answer
from puzzles import is_true

PUZZLES = Path("data/train_4.jsonl")
TEMPERATURES = [0.7, 0.85, 1.0]
TRIES = 4
PUZZLES_PER_BATCH = 8
STEP = re.compile(r"^- (\w+)'s statement: .*?(True|False), from a (knight|knave): (fits|contradiction)\.$")


def read_cases(answer, puzzle):
    """The different cases an answer lists, and whether each checked step is right."""
    names, statements = puzzle["names"], puzzle["statements"]
    cases, steps, roles = set(), [], None
    for line in answer.splitlines():
        if line.startswith("Case "):
            found = dict(re.findall(r"(\w+)=(knight|knave)", line))
            roles = tuple(found[n] == "knight" for n in names) if set(found) == set(names) else None
            if roles:
                cases.add(roles)
        elif roles and line.startswith("- "):
            match = STEP.match(line)
            if not match or match[1] not in names:
                steps.append(False)
                continue
            speaker = names.index(match[1])
            truth = is_true(tuple(statements[speaker]), roles)
            works = truth == roles[speaker]
            steps.append(
                match[2] == str(truth)
                and match[3] == ("knight" if roles[speaker] else "knave")
                and match[4] == ("fits" if works else "contradiction")
            )
    return cases, steps


def coverage(n_cases, n_people):
    """Which of the judge's four coverage levels an answer reaches (see judge.py)."""
    share = n_cases / 2 ** n_people
    return 3 if share == 1 else 2 if share > 0.75 else 1 if share > 0.5 else 0


def report(answers, puzzles):
    """One row of numbers for each temperature."""
    groups = {}
    for row in answers:
        groups.setdefault(row["temperature"], {}).setdefault(row["id"].split("#")[0], []).append(row)
    result = {}
    for temperature, by_puzzle in sorted(groups.items()):
        right, n_cases, steps, same, useful = [], [], [], 0, 0
        for name, rows in by_puzzle.items():
            puzzle, kinds = puzzles[name], set()
            for row in rows:
                cases, checked = read_cases(row["answer"], puzzle)
                correct = parse_answer(row["answer"], puzzle["names"]) == puzzle["solution"]
                right.append(correct)
                n_cases.append(len(cases))
                steps += checked
                kinds.add((correct, coverage(len(cases), puzzle["n_people"])))
            same += len({row["answer"] for row in rows}) == 1
            useful += len(kinds) > 1
        rows = [row for group in by_puzzle.values() for row in group]
        result[temperature] = {
            "puzzles": len(by_puzzle),
            "all_same": same / len(by_puzzle),
            "useful": useful / len(by_puzzle),
            "right": sum(right) / len(rows),
            "steps_right": sum(steps) / max(len(steps), 1),
            "cases": sum(n_cases) / len(rows),
            "over_half": sum(n > 8 for n in n_cases) / len(rows),
            "cut_off": sum(not row["finished"] for row in rows) / len(rows),
        }
    return result


def write(args, puzzles):
    import torch

    from student import answer, load_student, make_messages

    lines = args.file.read_text().splitlines() if args.file.exists() else []
    done = {(r["temperature"], r["id"]) for r in map(json.loads, lines)}
    rows = list(puzzles.values())[-args.limit:]
    # Every temperature gets the same puzzles, a few at a time, so even an unfinished run is a fair comparison.
    batches = [
        (t, rows[i : i + PUZZLES_PER_BATCH])
        for i in range(0, len(rows), PUZZLES_PER_BATCH) for t in args.temperatures
    ]
    model, tokenizer = load_student(args.adapter)
    start = time.time()
    for number, (temperature, batch) in enumerate(batches, start=1):
        todo = [(f"{r['id']}#{k}", r) for r in batch for k in range(TRIES)]
        if all((temperature, name) in done for name, _ in todo):
            continue
        torch.manual_seed(number)
        texts = answer(model, tokenizer, [make_messages(r) for _, r in todo], temperature=temperature)
        with args.file.open("a") as file:
            for (name, _), (text, finished) in zip(todo, texts):
                file.write(json.dumps({"temperature": temperature, "id": name, "answer": text, "finished": finished}) + "\n")
        print(f"batch {number}/{len(batches)} (temperature {temperature}), {time.time() - start:.0f}s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["write", "report"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--adapter")
    parser.add_argument("--temperatures", type=float, nargs="+", default=TEMPERATURES)
    parser.add_argument("--limit", type=int, default=24, help="how many puzzles")
    args = parser.parse_args()
    puzzles = {r["id"]: r for r in map(json.loads, PUZZLES.read_text().splitlines())}
    if args.action == "write":
        return write(args, puzzles)
    answers = [json.loads(line) for line in args.file.read_text().splitlines()]
    print(f"{'temperature':>11}{'puzzles':>9}{'all 4 same':>12}{'can compare':>13}{'right':>7}{'steps right':>13}"
          f"{'cases':>7}{'over 8 cases':>14}{'cut off':>9}")
    for t, r in report(answers, puzzles).items():
        print(f"{t:>11}{r['puzzles']:>9}{r['all_same']:>12.0%}{r['useful']:>13.0%}{r['right']:>7.0%}{r['steps_right']:>13.1%}"
              f"{r['cases']:>7.1f}{r['over_half']:>14.0%}{r['cut_off']:>9.0%}")
    print("\ncan compare: attempts differ in right/wrong or in how many cases they cover, so the scores can teach something.")


if __name__ == "__main__":
    main()
