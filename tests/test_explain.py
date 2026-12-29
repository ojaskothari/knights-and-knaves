"""Tests for training on the example explanations. Free."""

import json
import sys
from pathlib import Path

import pytest

import explain


def test_all_examples_load_and_none_are_check_puzzles():
    examples = explain.read_examples()
    assert len(examples) == 50
    check = {json.loads(line)["id"] for line in explain.CHECK_PUZZLES.read_text().splitlines()}
    assert not check & set(examples)


def test_prompt_has_the_puzzle_and_solution_but_not_the_example():
    for lesson in explain.load_examples():
        prompt = lesson["prompt"][0]["content"]
        assert "Who is a knight" in prompt and "Every statement fits." in prompt
        assert lesson["completion"][0]["content"] not in prompt


@pytest.mark.parametrize("text", ["(write here)", "", "word " * 76])
def test_rejects_missing_or_long_examples(tmp_path, text):
    path = tmp_path / "examples.md"
    path.write_text(f"# Title\n\n## 1\n<!-- train-0001 -->\n\n**Your explanation:**\n\n{text}\n")
    with pytest.raises(ValueError):
        explain.read_examples([path])


def test_trains_then_writes_and_continues(tmp_path, monkeypatch):
    pytest.importorskip("trl")
    from transformers import AutoTokenizer, Qwen2Config, Qwen2ForCausalLM

    import student

    tokenizer = AutoTokenizer.from_pretrained(student.MODEL, padding_side="left")
    longest = max(
        len(tokenizer(tokenizer.apply_chat_template(x["prompt"] + x["completion"], tokenize=False))["input_ids"])
        for x in explain.load_examples()
    )
    assert longest < 2048  # nothing gets cut off

    def tiny(adapter=None):
        model = Qwen2ForCausalLM(Qwen2Config(
            vocab_size=len(tokenizer), hidden_size=16, intermediate_size=32, num_hidden_layers=1,
            num_attention_heads=2, num_key_value_heads=2,
        ))
        if adapter:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
        return model, tokenizer

    monkeypatch.setattr(student, "load_student", tiny)
    monkeypatch.setattr(student, "TEMPERATURE", student.TEMPERATURE)

    def run(*args):
        monkeypatch.setattr(sys, "argv", ["explain.py", *map(str, args)])
        explain.main()

    run("train", tmp_path / "run", "--epochs", 1)
    steps = json.loads((tmp_path / "run/checkpoint-13/trainer_state.json").read_text())["global_step"]
    assert steps == 13
    out = tmp_path / "after.jsonl"
    run("write", out, "--adapter", tmp_path / "run/final", "--limit", 1)
    run("write", out, "--adapter", tmp_path / "run/final", "--limit", 2)
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert len({row["id"] for row in rows}) == len(rows) == 2
    assert all(len(row["explanations"]) == 4 for row in rows)
