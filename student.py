"""The student: Qwen2.5-1.5B-Instruct answering puzzles.

    python student.py data/dev.jsonl results/dev_answers.jsonl [--limit 8]
"""

import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_NEW_TOKENS = 768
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


def load_student():
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    dtype = torch.float32 if device == "cpu" else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=dtype).to(device).eval()
    return model, tokenizer


@torch.inference_mode()
def answer(model, tokenizer, rows):
    """Answer a batch of puzzles with plain sampling. Returns (text, finished) pairs."""
    prompts = [
        tokenizer.apply_chat_template(make_messages(row), tokenize=False, add_generation_prompt=True)
        for row in rows
    ]
    inputs = tokenizer(prompts, return_tensors="pt", padding=True).to(model.device)
    output = model.generate(
        **inputs, max_new_tokens=MAX_NEW_TOKENS,
        do_sample=True, temperature=TEMPERATURE, top_p=1.0, top_k=0, repetition_penalty=1.0,
    )
    new_tokens = output[:, inputs["input_ids"].shape[1]:]
    end = tokenizer.convert_tokens_to_ids("<|im_end|>")
    return [(tokenizer.decode(t, skip_special_tokens=True).strip(), end in t.tolist()) for t in new_tokens]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("puzzles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--batch-size", type=int, default=20)
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.puzzles.read_text().splitlines()][: args.limit]
    torch.manual_seed(0)
    model, tokenizer = load_student()
    args.output.parent.mkdir(exist_ok=True)
    start = time.time()
    with args.output.open("w") as file:
        for i in range(0, len(rows), args.batch_size):
            batch = rows[i : i + args.batch_size]
            for row, (text, finished) in zip(batch, answer(model, tokenizer, batch)):
                file.write(json.dumps({"id": row["id"], "answer": text, "finished": finished}) + "\n")
            file.flush()
            print(f"{i + len(batch)}/{len(rows)} answers, {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
