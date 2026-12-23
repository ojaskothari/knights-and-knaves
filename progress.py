"""Show how training is going. Free: reads the saved attempts, no API calls.

    python progress.py grpo-stage1 [--every 25]
"""

import argparse
import json
from pathlib import Path


def summarize(attempts, every):
    """Average the attempts over each block of steps."""
    blocks = {}
    for row in attempts:
        blocks.setdefault(row["step"] // every, []).append(row)
    result = []
    for block, rows in sorted(blocks.items()):
        graded = [r for r in rows if r["verdict"]]
        n = max(len(graded), 1)
        result.append({
            "steps": f"{block * every}-{(block + 1) * every - 1}",
            "score": sum(r["score"] for r in graded) / n,
            "approved": sum(r["verdict"]["answer_correct"] for r in graded) / n,
            "reasoning": sum(r["verdict"]["reasoning"] for r in graded) / n,
            "clear": sum(r["clear_answer"] for r in rows) / len(rows),
            "failed": len(rows) - len(graded),
        })
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("--every", type=int, default=25)
    args = parser.parse_args()
    if not (args.run / "attempts.jsonl").exists():
        raise SystemExit("No attempts yet: training stopped before Claude graded anything.")
    attempts = [json.loads(line) for line in (args.run / "attempts.jsonl").read_text().splitlines()]
    print(f"{'steps':>9}{'judge score':>13}{'judged right':>14}{'reasoning':>11}{'clear answer':>14}{'failed calls':>14}")
    for r in summarize(attempts, args.every):
        print(f"{r['steps']:>9}{r['score']:>13.2f}{r['approved']:>14.0%}{r['reasoning']:>8.1f}/10"
              f"{r['clear']:>14.0%}{r['failed']:>14}")
    cost = sum(r["cost"] for r in attempts)
    print(f"\n{len(attempts)} attempts, ${cost:.3f} spent, ${cost / len(attempts):.5f} per attempt")


if __name__ == "__main__":
    main()
