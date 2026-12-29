"""Pick varied training puzzles for the example explanations.

    python pick.py write_these_2.md 8 32     (file, two-person count, three-person count)

Skips step 1 puzzles and three-person puzzles whose logic matches a dev/test puzzle.
Logic is compared by truth table, so differently worded but equal statements match.
"""
import json, random, re, sys
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from puzzles import is_true, solve


def load(path):
    return [json.loads(line) for line in open(path)]


def logic(row):
    """Same key when puzzles are equal up to names, speaking order and wording."""
    s, n = [tuple(x) for x in row["statements"]], row["n_people"]
    return n, min(
        tuple(tuple(is_true(s[p[i]], [r[p.index(j)] for j in range(n)]) for r in product((True, False), repeat=n)) for i in range(n))
        for p in permutations(range(n)))


def main():
    out, two, three = HERE / sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if out.exists():
        sys.exit(f"{out} exists; not overwriting")
    tests = {logic(r) for name in ("dev", "test") for r in load(ROOT / f"data/{name}.jsonl")}
    seen = {r["id"] for r in load(ROOT / "results/explanations/step1_original.jsonl")}
    train = load(ROOT / "data/train.jsonl")
    seen_logic = {logic(r) for r in train if r["id"] in seen and r["n_people"] == 3}
    usable = [r for r in train if r["n_people"] == 2 or logic(r) not in tests]
    print("usable", {n: sum(r["n_people"] == n for r in usable) for n in (2, 3)}, "of", len(train))
    earlier = {i for f in HERE.glob("write_these*.md") for i in re.findall(r"<!-- (train-\d+) -->", f.read_text())}
    pool = [r for r in usable if r["id"] not in seen | earlier and (r["n_people"] == 2 or logic(r) not in seen_logic)]
    random.Random(1).shuffle(pool)
    picked, kinds, answers, used = [], {}, {}, {logic(r) for r in train if r["id"] in earlier}
    for n, want in ((2, two), (3, three)):
        for _ in range(want):
            def cost(r):
                k = [s[0] for s in r["statements"]]
                return sum(kinds.get(x, 0) for x in k) + 3 * (len(k) - len(set(k))) + 2 * answers.get((n, sum(v == "knight" for v in r["solution"].values())), 0)
            r = min((r for r in pool if r["n_people"] == n and logic(r) not in used), key=cost)
            assert len(solve([tuple(s) for s in r["statements"]])) == 1
            picked.append(r); used.add(logic(r))
            for s in r["statements"]: kinds[s[0]] = kinds.get(s[0], 0) + 1
            a = (n, sum(v == "knight" for v in r["solution"].values())); answers[a] = answers.get(a, 0) + 1
    print(kinds, answers)
    text = [f"# Write {two + three} explanations", "",
            "For each puzzle, explain to a beginner why the answer is right. Write how you'd say it to a friend.", "",
            "- 75 words at most.",
            "- Give the key reason. Don't list every case.",
            "- Every step must be true. A knave's statement has to be false.", "",
            "Handy trick: suppose someone is the opposite of their real role and show what breaks.", "",
            "Replace each `(write here)` and save."]
    for i, r in enumerate(picked, 1):
        roles = [r["solution"][n] == "knight" for n in r["names"]]
        said = r["puzzle"].split("\n\n")[1].split("\n")
        text += ["", f"## {i}", f"<!-- {r['id']} -->", ""]
        text += [f"- {line} ({'true' if is_true(tuple(s), roles) else 'false'})" for line, s in zip(said, r["statements"])]
        text += ["", "**Answer:** " + ", ".join(f"{n} = {v}" for n, v in r["solution"].items()), "", "**Your explanation:**", "", "(write here)"]
    out.write_text("\n".join(text) + "\n")


main()
