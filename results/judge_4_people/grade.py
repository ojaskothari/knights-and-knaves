"""Check the training judge on 4-person practice answers.

    python results/judge_4_people/grade.py ANSWERS OUTPUT [--rounds 2]

verdicts_old_prompt.jsonl and verdicts_first_fix.jsonl used earlier judge prompts.

Runs on the Claude plan through the claude command, not on API credit. Claude sees
the puzzle and the answer, never the key. Running it again grades only what's missing.
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from judge import EFFORT, MODEL, SYSTEM, Verdict, score_verdict

CLAUDE = sorted(glob.glob(os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude")))[-1]
ENV = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
FORMAT = """

Reply with only a JSON object with these fields, in this order:
{"own_solution": [{"name": "...", "role": "knight" or "knave"}, ...], "main_mistake": "the student's most important mistake, or none", "reasoning": 0 to 10, "answer_correct": true or false}"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("answers", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--puzzles", type=Path, default=ROOT / "data/dev.jsonl")
    args = parser.parse_args()
    OUT = args.output
    puzzles = {r["id"]: r for r in map(json.loads, open(args.puzzles)) if r["n_people"] == 4}
    answers = [r for r in map(json.loads, open(args.answers)) if r["id"].split("#")[0] in puzzles]
    done = {(r["id"], r["round"]) for r in map(json.loads, open(OUT))} if OUT.exists() else set()
    jobs = [(a, k) for k in range(args.rounds) for a in answers if (a["id"], k) not in done]
    lock, bad = threading.Lock(), []

    def grade(job):
        a, k = job
        if len(bad) >= 5:
            return
        text = f"<puzzle>\n{puzzles[a['id'].split('#')[0]]['puzzle']}\n</puzzle>\n\n<student_work>\n{a['answer']}\n</student_work>"
        error = ""
        for _ in range(2):
            try:
                p = subprocess.run([CLAUDE, "-p", "--model", MODEL, "--effort", EFFORT, "--tools", "", "--strict-mcp-config",
                                    "--setting-sources", "", "--no-session-persistence", "--system-prompt", SYSTEM + FORMAT, "--output-format", "json"],
                                   input=text, capture_output=True, text=True, cwd=tempfile.mkdtemp(), env=ENV, timeout=240)
                reply = json.loads(p.stdout)
                error = str(reply.get("result"))[:200]
                v = Verdict.model_validate_json(re.search(r"\{.*\}", reply["result"], re.S)[0])
                with lock, open(OUT, "a") as f:
                    f.write(json.dumps({"id": a["id"], "round": k, "score": score_verdict(v), **v.model_dump(), "usage": reply.get("usage")}) + "\n")
                return
            except Exception as e:
                error = repr(e)[:200] + error
        bad.append(error)

    start = time.time()
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(grade, jobs))
    print(f"{time.time() - start:.0f}s, {len(jobs)} jobs, {len(bad)} errors", bad[:2])


if __name__ == "__main__":
    main()
