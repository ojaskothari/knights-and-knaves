"""Tests for the worked solutions and for training on them. Free."""

import json
from pathlib import Path

import pytest

from answers import has_clean_format, is_correct
from lessons import write_solution

ROWS = [json.loads(line) for name in ("train", "dev") for line in Path(f"data/{name}.jsonl").read_text().splitlines()]


def lesson(row):
    return write_solution([tuple(s) for s in row["statements"]], row["names"])


def test_every_lesson_reaches_the_right_answer():
    for row in ROWS:
        text = lesson(row)
        assert is_correct(text, row["solution"]), row["id"]
        assert has_clean_format(text, row["names"]), row["id"]


def test_every_case_is_checked_and_only_one_fits():
    for row in ROWS:
        text = lesson(row)
        cases = 2 ** row["n_people"]
        assert text.count("\nCase ") == cases
        assert text.count("contradiction.") == cases - 1
        assert text.count("Every statement fits.") == 1


def test_explains_an_if_statement():
    # Ava: "If Ben is a knight, then I am a knave."  Ben: "Ava is a knave."
    text = write_solution([("if", 1, True, 0, False), ("is", 0, False)], ["Ava", "Ben"])
    assert "- Ava: If Ben is a knight, then Ava is a knave." in text
    assert (
        "Case 1: Ava=knight, Ben=knight\n- Ava's statement: Ben is a knight, so the \"if\" part is true, "
        "and Ava is a knight. False, from a knight: contradiction."
    ) in text


def test_trains_on_lessons_and_resumes(tmp_path):
    pytest.importorskip("trl")
    from transformers import AutoTokenizer, Qwen2Config, Qwen2ForCausalLM

    from student import MODEL
    from teach import load_lessons, make_trainer

    tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
    path = tmp_path / "lessons.jsonl"
    path.write_text("".join(json.dumps({**row, "lesson": lesson(row)}) + "\n" for row in ROWS[:4]))
    lessons = load_lessons(path)

    def trainer(steps):
        model = Qwen2ForCausalLM(Qwen2Config(
            vocab_size=len(tokenizer), hidden_size=16, intermediate_size=32, num_hidden_layers=1,
            num_attention_heads=2, num_key_value_heads=2,
        ))
        return make_trainer(
            model, tokenizer, lessons, tmp_path / "run", 1, 1e-3, use_cpu=True, bf16=False, max_steps=steps,
            save_steps=1, warmup_steps=0, gradient_accumulation_steps=1,
        )

    first = trainer(2)
    row = first.train_dataset[0]
    learned = [label for label in row["labels"] if label != -100]
    text = tokenizer.decode(learned)
    assert text.startswith("A knight's statement must be true")  # it learns the solution, not the question
    assert "<|im_end|>" in text  # and when to stop
    first.train()
    resumed = trainer(3)
    resumed.train(resume_from_checkpoint=str(tmp_path / "run/checkpoint-2"))
    assert resumed.state.global_step == 3
    resumed.save_model(str(tmp_path / "run/final"))
    assert (tmp_path / "run/final/adapter_config.json").exists()
