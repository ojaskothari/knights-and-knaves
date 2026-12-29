"""Teach the student to explain answers, using the example explanations. Free: no API calls.

    python explain.py write before.jsonl
    python explain.py train explain-run
    python explain.py write after.jsonl --adapter explain-run/final

"write" explains the 50 step 1 puzzles, 4 times each. None of them are training examples.
Run it before and after training: the prompt has changed since step 1, so the old
explanations are not a fair "before". Repeating a command continues an unfinished run.
"""

import argparse
import json
import re
import time
from pathlib import Path

from lessons import write_solution

PUZZLES = Path("data/train.jsonl")
EXAMPLES = [Path("results/examples/write_these.md"), Path("results/examples/write_these_2.md")]
CHECK_PUZZLES = Path("results/explanations/step1_original.jsonl")
MAX_WORDS = 75
TRIES = 4
TEMPERATURE = 0.9  # the same as step 1

PROMPT = """\
Here is a logic puzzle and its full solution. Explain to a beginner why the answer is right, in at most {max_words} words. Give the key reason, not every case.

Puzzle:
{puzzle}

Full solution:
{solution}"""


def make_messages(puzzle, solution):
    return [{"role": "user", "content": PROMPT.format(max_words=MAX_WORDS, puzzle=puzzle, solution=solution)}]


def read_examples(paths=EXAMPLES):
    """Return {puzzle id: explanation}. Stops if one is missing, repeated or too long."""
    found = {}
    for path in paths:
        for section in re.split(r"^## \d+\n", Path(path).read_text(), flags=re.M)[1:]:
            puzzle_id = re.search(r"<!-- (\S+) -->", section)[1]
            text = section.split("**Your explanation:**")[1].strip()
            if not text or "(write here)" in text:
                raise ValueError(f"{puzzle_id} has no explanation yet")
            if len(text.split()) > MAX_WORDS:
                raise ValueError(f"{puzzle_id} has {len(text.split())} words; the limit is {MAX_WORDS}")
            if puzzle_id in found:
                raise ValueError(f"{puzzle_id} appears twice")
            found[puzzle_id] = text
    return found


def load_examples(paths=EXAMPLES):
    """Turn the examples into chat prompts, each with its ideal reply."""
    puzzles = {row["id"]: row for row in map(json.loads, PUZZLES.read_text().splitlines())}
    lessons = []
    for puzzle_id, text in read_examples(paths).items():
        row = puzzles[puzzle_id]
        solution = write_solution([tuple(s) for s in row["statements"]], row["names"])
        lessons.append({
            "prompt": make_messages(row["puzzle"], solution),
            "completion": [{"role": "assistant", "content": text}],
        })
    return lessons


def train(args):
    from transformers.trainer_utils import get_last_checkpoint

    from student import load_student
    from teach import make_trainer

    lessons = load_examples()
    args.output.mkdir(parents=True, exist_ok=True)
    model, tokenizer = load_student()
    model.train()
    # Small updates, because there are only 50 examples: 13 per pass.
    trainer = make_trainer(
        model, tokenizer, lessons, args.output, args.epochs, args.learning_rate,
        per_device_train_batch_size=1, gradient_accumulation_steps=4, warmup_steps=5, save_strategy="epoch",
    )
    trainer.train(resume_from_checkpoint=get_last_checkpoint(str(args.output)))
    trainer.save_model(str(args.output / "final"))
    print(f"Done: {len(lessons)} examples. Adapter saved to {args.output / 'final'}")


def write(args):
    import torch

    import student

    rows = [json.loads(line) for line in CHECK_PUZZLES.read_text().splitlines()][: args.limit]
    lines = args.output.read_text().splitlines() if args.output.exists() else []
    done = {json.loads(line)["id"] for line in lines}
    todo = [(i, row) for i, row in enumerate(rows) if row["id"] not in done]
    print(f"{len(done)} puzzles already explained, {len(todo)} to go", flush=True)
    if not todo:
        return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    student.TEMPERATURE = TEMPERATURE
    model, tokenizer = student.load_student(args.adapter)
    start = time.time()
    for count, (i, row) in enumerate(todo, start=1):
        torch.manual_seed(i)
        chats = [make_messages(row["puzzle"], row["solution_text"])] * TRIES
        replies = student.answer(model, tokenizer, chats, max_new_tokens=250)
        saved = {k: row[k] for k in ("id", "n_people", "names", "puzzle", "solution", "solution_text")}
        saved["explanations"] = [text for text, _ in replies]
        saved["finished"] = [finished for _, finished in replies]
        with args.output.open("a") as file:
            file.write(json.dumps(saved) + "\n")
        print(f"{count}/{len(todo)} puzzles, {time.time() - start:.0f}s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True)
    p = commands.add_parser("train")
    p.add_argument("output", type=Path, help="where to save checkpoints")
    p.add_argument("--epochs", type=float, default=4)
    p.add_argument("--learning-rate", type=float, default=1e-4)
    p.set_defaults(run=train)
    p = commands.add_parser("write")
    p.add_argument("output", type=Path)
    p.add_argument("--adapter", help="a trained adapter, for the check after training")
    p.add_argument("--limit", type=int, help="use only the first few puzzles")
    p.set_defaults(run=write)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
