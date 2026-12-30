"""The student: Qwen2.5-3B-Instruct answering puzzles. Needs a GPU such as Colab's.

    python student.py data/dev.jsonl results/dev_answers.jsonl [--limit 8]
    python student.py data/test.jsonl results/test_before.jsonl --two-person-tries 5

Running it again continues an unfinished run.
"""

import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-3B-Instruct"  # the first runs, up to 2026-12-22, used the 1.5B version
MAX_NEW_TOKENS = 1536  # room to check all 16 cases of a 4-person puzzle
TEMPERATURE = 0.7  # at 1.0, some answers drifted into nonsense

PROMPT = """\
Solve this logic puzzle. Think step by step, and check that every statement fits your answer: a knight's statement must be true and a knave's must be false.

{puzzle}

End with one line giving the role of {people}. For example, if the people were Zoe and Max, the last line would look like this:
Answer: Zoe=knight, Max=knave"""


def make_messages(row):
    """The chat prompt for one puzzle. Uses the names but never the solution."""
    people = ", ".join(row["names"][:-1]) + f" and {row['names'][-1]}"
    return [{"role": "user", "content": PROMPT.format(puzzle=row["puzzle"], people=people)}]


def load_student(adapter=None):
    """Load Qwen, plus a trained adapter if there is one."""
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    dtype = torch.float32 if device == "cpu" else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=dtype)
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    return model.to(device).eval(), tokenizer


@torch.inference_mode()
def answer(model, tokenizer, chats, max_new_tokens=MAX_NEW_TOKENS, temperature=TEMPERATURE):
    """Reply to a batch of chats with plain sampling. Returns (text, finished) pairs."""
    prompts = [
        tokenizer.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
        for chat in chats
    ]
    inputs = tokenizer(prompts, return_tensors="pt", padding=True).to(model.device)
    output = model.generate(
        **inputs, max_new_tokens=max_new_tokens,
        do_sample=True, temperature=temperature, top_p=1.0, top_k=0, repetition_penalty=1.0,
    )
    new_tokens = output[:, inputs["input_ids"].shape[1]:]
    end = tokenizer.convert_tokens_to_ids("<|im_end|>")
    return [(tokenizer.decode(t, skip_special_tokens=True).strip(), end in t.tolist()) for t in new_tokens]


def plan_attempts(rows, two_person_tries=1):
    """List (attempt id, puzzle) pairs, smallest puzzles first.

    There are few two-person test puzzles, so each can be tried several times
    for a steadier number. Ids look like "test-0004#2".
    """
    rows = sorted(rows, key=lambda row: row["n_people"])
    return [
        (f"{row['id']}#{k}", row)
        for row in rows
        for k in range(two_person_tries if row["n_people"] == 2 else 1)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("puzzles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--two-person-tries", type=int, default=1)
    parser.add_argument("--adapter", help="a trained adapter, for testing after training")
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.puzzles.read_text().splitlines()][: args.limit]
    attempts = plan_attempts(rows, args.two_person_tries)
    args.output.parent.mkdir(exist_ok=True)
    # Pick up where an interrupted run stopped.
    lines = args.output.read_text().splitlines() if args.output.exists() else []
    done = {json.loads(line)["id"] for line in lines}
    todo = [attempt for attempt in attempts if attempt[0] not in done]
    print(f"{len(done)} answers already saved, {len(todo)} to go", flush=True)

    model, tokenizer = load_student(args.adapter)
    start = time.time()
    for i in range(0, len(todo), args.batch_size):
        batch = todo[i : i + args.batch_size]
        torch.manual_seed(len(done) + i)
        answers = answer(model, tokenizer, [make_messages(row) for _, row in batch])
        # Close the file after every batch: Google Drive may not upload a file that stays open.
        with args.output.open("a") as file:
            for (attempt_id, _), (text, finished) in zip(batch, answers):
                file.write(json.dumps({"id": attempt_id, "answer": text, "finished": finished}) + "\n")
        print(f"{i + len(batch)}/{len(todo)} answers, {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
