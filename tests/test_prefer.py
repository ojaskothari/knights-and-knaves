"""Train a tiny random model on fake pairs, to check the whole RLAIF training path without a GPU."""

import json

import pytest

pytest.importorskip("trl")

QUESTION = [{"role": "user", "content": "Who is a knight?"}]


def reply(text):
    return [{"role": "assistant", "content": text}]


@pytest.fixture(scope="module")
def tokenizer():
    from transformers import AutoTokenizer

    from student import MODEL

    try:
        return AutoTokenizer.from_pretrained(MODEL)
    except OSError:
        pytest.skip("the student's tokenizer isn't downloaded")


def tiny_model(tokenizer):
    import torch
    from transformers import Qwen2Config, Qwen2ForCausalLM

    torch.manual_seed(0)
    return Qwen2ForCausalLM(Qwen2Config(
        vocab_size=len(tokenizer), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
        num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=2048,
    ))


def test_training_learns_to_prefer_the_chosen_answer(tokenizer, tmp_path):
    from prefer import make_trainer

    pairs = [{"prompt": QUESTION, "chosen": reply("Ava, by contradiction."), "rejected": reply("Just pick one.")}] * 8
    trainer = make_trainer(
        tiny_model(tokenizer), tokenizer, pairs, tmp_path, epochs=8, learning_rate=1e-2,
        gradient_accumulation_steps=1, warmup_steps=0, use_cpu=True,
    )
    trainer.train()
    margins = [log["rewards/margins"] for log in trainer.state.log_history if "rewards/margins" in log]
    assert margins[-1] > margins[0] + 0.1
    trainer.save_model(str(tmp_path / "final"))
    assert (tmp_path / "final" / "adapter_config.json").exists()


def test_real_pairs_fit_without_being_cut_off(tokenizer):
    from pathlib import Path

    from prefer import load_pairs

    path = Path("results/rlaif/pairs.jsonl")
    if not path.exists():
        pytest.skip("no pairs yet")
    puzzles = {row["id"]: row for row in map(json.loads, Path("data/train.jsonl").read_text().splitlines())}
    pairs = load_pairs(path, puzzles)
    longest = max(
        len(tokenizer(tokenizer.apply_chat_template(p["prompt"] + p[side], tokenize=False))["input_ids"])
        for p in pairs for side in ("chosen", "rejected")
    )
    print("longest", longest)
    assert longest < 1536
