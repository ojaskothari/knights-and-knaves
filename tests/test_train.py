"""Tests for training. They use a fake judge, so they cost nothing."""

import json
from argparse import Namespace
from types import SimpleNamespace

import pytest

import train
from judge import MAX_CALL_COST, Judgment, Verdict

CLEAR = "Answer: Ava=knight, Ben=knave"


def judgment(score, cost=0.001):
    if score is None:
        return Judgment(None, error="server error 500")
    verdict = Verdict(own_solution=[], main_mistake="none", reasoning=5, answer_correct=True)
    return Judgment(score, verdict, cost=cost)


def call(reward, texts):
    n = len(texts)
    return reward(
        completions=[[{"role": "assistant", "content": t}] for t in texts], id=["p"] * n,
        puzzle=["P"] * n, names=[["Ava", "Ben"]] * n, trainer_state=SimpleNamespace(global_step=3),
    )


def test_puzzles_are_loaded_without_the_answer_key():
    rows = train.load_puzzles([2])
    assert len(rows) == 300
    assert all(set(row) == {"id", "puzzle", "names", "n_people"} for row in rows)


def test_four_person_puzzles_load_without_the_answer_key():
    rows = train.load_puzzles([4], "data/train_4.jsonl")
    assert len(rows) == 400
    assert all(set(row) == {"id", "puzzle", "names", "n_people"} for row in rows)


@pytest.mark.parametrize("extra, message", [
    ([], "No puzzles with"),  # the default is 2 people, and this file has none
    (["--people", "4", "--adapter", "missing"], "No adapter_config.json"),
])
def test_setup_mistakes_stop_before_anything_is_spent(tmp_path, monkeypatch, extra, message):
    monkeypatch.setattr(train, "make_client", lambda: pytest.fail("reached the paid part"))
    command = ["train.py", "--output", str(tmp_path / "run"), "--steps", "1", "--budget", "1"]
    monkeypatch.setattr("sys.argv", command + ["--puzzles", "data/train_4.jsonl"] + extra)
    with pytest.raises(SystemExit, match=message):
        train.main()


def test_reward_is_the_score_plus_a_clear_answer_bonus(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "judge_many", lambda client, pairs: [judgment(0.5), judgment(0.1), judgment(None)])
    reward = train.JudgeReward(None, tmp_path / "log.jsonl")
    rewards = call(reward, [CLEAR, "no idea", CLEAR])
    assert rewards[:2] == [pytest.approx(0.7), pytest.approx(0.1)]
    assert rewards[2] is None  # a failed call is skipped, not scored 0
    assert len((tmp_path / "log.jsonl").read_text().splitlines()) == 3


def test_stops_if_every_call_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "judge_many", lambda client, pairs: [judgment(None) for _ in pairs])
    with pytest.raises(RuntimeError, match="Every judge call failed"):
        call(train.JudgeReward(None, tmp_path / "log.jsonl"), [CLEAR, CLEAR])


def test_spending_carries_over_when_a_run_resumes(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "judge_many", lambda client, pairs: [judgment(0.5) for _ in pairs])
    call(train.JudgeReward(None, tmp_path / "log.jsonl"), [CLEAR] * 4)
    assert train.JudgeReward(None, tmp_path / "log.jsonl").spent == pytest.approx(0.004)


def test_budget_leaves_room_for_the_most_expensive_step():
    step = train.CALLS_PER_STEP * MAX_CALL_COST
    assert train.can_afford_step(1.0 - step - 0.0001, 1.0)
    assert not train.can_afford_step(1.0 - step + 0.0001, 1.0)


def test_notices_when_every_answer_is_the_same():
    window = train.SHORTCUT_WINDOW
    varied = ["knight/knave", "knave/knight", "knight/knight", None] * window
    assert not train.found_shortcut(varied)
    assert train.found_shortcut(varied + ["knight/knight"] * window)
    assert not train.found_shortcut(["knight/knight"] * (window - 1))  # too few to tell
    assert not train.found_shortcut([None] * window)  # unclear answers are not a shortcut


def test_shortcut_check_remembers_earlier_sessions(tmp_path, monkeypatch):
    monkeypatch.setattr(train, "judge_many", lambda client, pairs: [judgment(0.5) for _ in pairs])
    call(train.JudgeReward(None, tmp_path / "log.jsonl"), [CLEAR, "no idea"])
    assert train.JudgeReward(None, tmp_path / "log.jsonl").patterns == ["knight/knave", None]


@pytest.fixture
def tiny_run(tmp_path, monkeypatch):
    """Real GRPO training of a tiny random model on the CPU."""
    pytest.importorskip("trl")
    from transformers import AutoTokenizer, Qwen2Config, Qwen2ForCausalLM

    from student import MODEL

    tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
    sizes = dict(hidden_size=16, intermediate_size=32, num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2)

    def fake_judge_many(client, pairs):
        return [judgment(None if i == 0 else i / 4) for i in range(len(pairs))]  # includes a failed call

    monkeypatch.setattr(train, "judge_many", fake_judge_many)

    def run(steps, budget, output=tmp_path / "run", adapter=None, resume=None, rows=None, pause_at=None):
        output.mkdir(exist_ok=True)
        model = Qwen2ForCausalLM(Qwen2Config(vocab_size=len(tokenizer), **sizes))
        reward = train.JudgeReward(None, output / "attempts.jsonl")
        args = Namespace(output=output, steps=steps, budget=budget, adapter=adapter, learning_rate=1e-3,
                         temperature=1.0, pause_at=pause_at)
        trainer = train.make_trainer(
            model, tokenizer, rows or train.load_puzzles([2])[:8], reward, args,
            use_cpu=True, bf16=False, max_completion_length=8, save_steps=1,
        )
        lora = {k: v.detach().clone() for k, v in trainer.model.named_parameters() if v.requires_grad}
        trainer.train(resume_from_checkpoint=resume)
        moved = any((v != lora[k]).any() for k, v in trainer.model.named_parameters() if v.requires_grad)
        trainer.save_model(str(output / "final"))
        return trainer, reward, moved

    return run


def test_trains_saves_and_resumes(tiny_run, tmp_path):
    trainer, reward, moved = tiny_run(steps=2, budget=100)
    assert trainer.state.global_step == 2
    assert moved  # the student's LoRA weights changed
    attempts = [json.loads(line) for line in (tmp_path / "run/attempts.jsonl").read_text().splitlines()]
    assert len(attempts) == 2 * train.CALLS_PER_STEP
    assert (tmp_path / "run/final/adapter_config.json").exists()

    trainer, resumed, _ = tiny_run(steps=3, budget=100, resume=str(tmp_path / "run/checkpoint-2"))
    assert trainer.state.global_step == 3
    assert resumed.spent > reward.spent


def test_stops_at_the_budget_and_can_continue_from_an_adapter(tiny_run, tmp_path):
    room_for_one_step = train.CALLS_PER_STEP * MAX_CALL_COST + 0.001
    trainer, _, _ = tiny_run(steps=5, budget=room_for_one_step)
    assert trainer.state.global_step == 1
    # Two steps, because the learning rate warms up from 0 and step 1 changes nothing.
    trainer, _, moved = tiny_run(steps=2, budget=100, output=tmp_path / "next", adapter=str(tmp_path / "run/final"))
    assert trainer.state.global_step == 2
    assert moved


def test_training_stops_at_a_shortcut(tiny_run, monkeypatch):
    monkeypatch.setattr(train, "answer_pattern", lambda text, names: "knight/knight")
    monkeypatch.setattr(train, "SHORTCUT_WINDOW", train.CALLS_PER_STEP)
    trainer, _, _ = tiny_run(steps=5, budget=100)
    assert trainer.state.global_step == 1


def test_each_step_judges_four_attempts_at_each_of_four_puzzles(tiny_run, tmp_path):
    rows = train.load_puzzles([4], "data/train_4.jsonl")[:8]
    trainer, _, _ = tiny_run(steps=2, budget=100, rows=rows)
    assert trainer.state.global_step == 2
    attempts = [json.loads(line) for line in (tmp_path / "run/attempts.jsonl").read_text().splitlines()]
    for step in (0, 1):
        ids = [a["id"] for a in attempts if a["step"] == step]
        assert len(ids) == 16
        assert all(ids.count(i) == 4 for i in ids)


def test_pauses_for_a_check_then_continues(tiny_run, tmp_path):
    trainer, first, _ = tiny_run(steps=4, budget=100, pause_at=2)
    assert trainer.state.global_step == 2
    trainer, second, _ = tiny_run(steps=4, budget=100, resume=str(tmp_path / "run/checkpoint-2"))
    assert trainer.state.global_step == 4
    assert second.spent == pytest.approx(2 * first.spent)  # no step was paid for twice


def test_a_finished_part_is_not_paid_for_again(tmp_path, monkeypatch):
    (tmp_path / "run/checkpoint-25").mkdir(parents=True)
    monkeypatch.setattr(train, "make_client", lambda: pytest.fail("reached the paid part"))
    monkeypatch.setattr("sys.argv", ["train.py", "--output", str(tmp_path / "run"), "--steps", "75",
                                     "--budget", "1", "--pause-at", "25"])
    with pytest.raises(SystemExit, match="Already trained to step 25"):
        train.main()
