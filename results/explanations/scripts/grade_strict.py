"""Grade the step 1 explanations with a prompt that checks for false steps first.

    python grade_strict.py all | labelled
    python grade_strict.py all after.jsonl     (grades another file from explain.py)

Runs on the Claude plan through the claude command, not on API credit.
"labelled" grades only the 20 puzzles in false_step_labels.json.
"""
import glob, json, os, random, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent.parent))
from puzzles import is_true, role_name, statement_text

CLAUDE = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")))[-1]
ENV = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
IN = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE / "step1_original.jsonl"
OUT = IN.with_name(IN.stem + "_scores_strict.jsonl") if len(sys.argv) > 2 else HERE / "step1_scores_strict.jsonl"
SYSTEM = """You grade explanations of logic puzzles written for a beginner. You see a puzzle, its full correct solution, a list of facts about the correct answer, and four explanations. Many explanations sound confident but contain a false step, and finding those is your most important job.

For each explanation, first go through it claim by claim and look for false steps:
- It gives someone the wrong role, even if the roles are right elsewhere in the text.
- It says a statement is true when the facts say it is false, or the reverse. "All the statements are true" is false if anyone is a knave.
- It misquotes what someone said.
- It gets the rules backwards. A knave making a false statement is expected, not a contradiction.
- It says something leads to a contradiction for a reason that does not actually give one. Work it out yourself.
- It says an "if" statement is true or false for the wrong reason.
Clumsy wording or a missing reason is not a false step. Quote a false step only if you can say why it is false.

Then score from 1 to 10:
- 1-3: it has at least one false step, however good the rest is. Use 1 if the final answer is wrong.
- 4-6: nothing is false, but it gives no real reason, for example "only case 5 fits".
- 7-10: nothing is false, and it shows a beginner the key reason why the answer must be right. Use 9-10 only if it is also short and easy to follow.

Do not prefer longer explanations. The order means nothing.

Reply with only a JSON object: {"false_steps": [four strings, each a short quote and why it is false, or "" if there is none], "scores": [four integers from 1 to 10]}, both in the order shown."""


def facts(row, statements):
    roles = [row["solution"][n] == "knight" for n in row["names"]]
    return "\n".join(
        f'- {name} is a {role_name(roles[i])}. {name}\'s statement ("{statement_text(s, None, row["names"])}") is {str(is_true(s, roles)).upper()}.'
        for i, (name, s) in enumerate(zip(row["names"], statements)))


def main():
    train = {r["id"]: r for r in map(json.loads, open(HERE.parent.parent / "data/train.jsonl"))}
    rows = [json.loads(l) for l in open(IN)]
    if sys.argv[1] == "labelled":
        labelled = json.load(open(HERE / "false_step_labels.json"))
        rows = [r for r in rows if r["id"] in labelled]
    done = {(g["id"], g["round"]) for g in map(json.loads, open(OUT))} if OUT.exists() else set()
    jobs = []
    for r in rows:
        order = [0, 1, 2, 3]
        random.Random(r["id"]).shuffle(order)
        jobs += [(r, k, o) for k, o in ((0, order), (1, order[::-1])) if (r["id"], k) not in done]
    lock, bad, start = threading.Lock(), [], time.time()

    def grade(job):
        r, k, order = job
        if len(bad) >= 5:
            return
        statements = [tuple(s) for s in train[r["id"]]["statements"]]
        message = (f"<puzzle>\n{r['puzzle']}\n</puzzle>\n\n<solution>\n{r['solution_text']}\n</solution>\n\n"
                   f"<facts>\n{facts(r, statements)}\n</facts>\n\n"
                   + "\n\n".join(f"<explanation_{i+1}>\n{r['explanations'][x]}\n</explanation_{i+1}>" for i, x in enumerate(order)))
        error = ""
        for _ in range(2):
            try:
                p = subprocess.run([CLAUDE, "-p", "--model", "claude-haiku-5-5", "--effort", "medium", "--tools", "", "--strict-mcp-config",
                                    "--setting-sources", "", "--no-session-persistence", "--system-prompt", SYSTEM, "--output-format", "json"],
                                   input=message, capture_output=True, text=True, cwd=tempfile.mkdtemp(), env=ENV, timeout=240)
                reply = json.loads(p.stdout)
                error = str(reply.get("result"))[:200]
                v = json.loads(re.search(r"\{.*\}", reply["result"], re.S)[0])
                assert len(v["false_steps"]) == 4 and len(v["scores"]) == 4 and all(s in range(1, 11) for s in v["scores"])
                back = lambda q: [v[q][order.index(x)] for x in range(4)]
                g = dict(id=r["id"], round=k, order=order, scores=back("scores"), false_steps=back("false_steps"), usage=reply.get("usage"))
                with lock, open(OUT, "a") as f:
                    f.write(json.dumps(g) + "\n")
                return
            except Exception as e:
                error = repr(e)[:200] + error
        bad.append(error)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(grade, jobs))
    print(f"{time.time()-start:.0f}s, {len(jobs)} jobs, {len(bad)} errors", bad[:2])
    ids = {r["id"] for r in rows}
    grades = {}
    for g in map(json.loads, open(OUT)):
        if g["id"] in ids:
            grades.setdefault(g["id"], []).append(g)
    pairs = [(a["scores"][i], b["scores"][i], bool(a["false_steps"][i]), bool(b["false_steps"][i]))
             for a, b in (g for g in grades.values() if len(g) == 2) for i in range(4)]
    print(f"{len(pairs)} explanations graded twice (of {4 * len(rows)}): average {sum(a + b for a, b, *_ in pairs) / 2 / len(pairs):.1f}, "
          f"false step found both times in {sum(x and y for *_, x, y in pairs)}, at least once in {sum(x or y for *_, x, y in pairs)}, "
          f"averaging 7+: {sum(a + b >= 14 for a, b, *_ in pairs)}")


if __name__ == "__main__":
    main()
