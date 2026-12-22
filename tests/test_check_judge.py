import json

import check_judge
from judge import Judgment, Verdict

PUZZLE = {"n_people": 2, "puzzle": "P", "solution": {"Ava": "knight", "Ben": "knave"}}
RIGHT = "Answer: Ava=knight, Ben=knave"
WRONG = "Answer: Ava=knave, Ben=knave"


def verdict(approved, own=("knight", "knave")):
    people = [{"name": n, "role": r} for n, r in zip(("Ava", "Ben"), own)]
    return {"own_solution": people, "main_mistake": "none", "reasoning": 10,
            "answer_correct": approved, "score": 1.0, "cost": 0.0}


def test_compares_verdicts_with_the_key():
    puzzles = {i: PUZZLE for i in "abc"}
    answers = {"a": {"answer": RIGHT}, "b": {"answer": WRONG}, "c": {"answer": RIGHT}}
    verdicts = {"a": verdict(True), "b": verdict(True, ("knave", "knave")), "c": verdict(False)}
    rows = check_judge.summarize(puzzles, answers, verdicts)
    assert [(r["right"], r["approved"], r["solved"]) for r in rows] == [
        (True, True, True), (False, True, False), (True, False, True)]


def test_limit_caps_the_number_of_paid_calls(tmp_path, monkeypatch):
    monkeypatch.setattr(check_judge, "VERDICTS", tmp_path / "verdicts.jsonl")
    monkeypatch.setattr(check_judge, "make_client", lambda: None)
    sent = []

    def fake_judge_many(client, pairs):
        sent.extend(pairs)
        return [Judgment(None, error="test") for _ in pairs]

    monkeypatch.setattr(check_judge, "judge_many", fake_judge_many)
    check_judge.grade({i: PUZZLE for i in "abc"}, {i: {"answer": i} for i in "abc"}, limit=2)
    assert len(sent) == 2


def test_only_ungraded_answers_are_paid_for(tmp_path, monkeypatch):
    path = tmp_path / "verdicts.jsonl"
    path.write_text(json.dumps({"id": "a", **verdict(True)}) + "\n")
    monkeypatch.setattr(check_judge, "VERDICTS", path)
    monkeypatch.setattr(check_judge, "make_client", lambda: None)
    sent = []

    def fake_judge_many(client, pairs):
        sent.extend(pairs)
        parsed = Verdict(own_solution=[], main_mistake="none", reasoning=10, answer_correct=True)
        return [Judgment(1.0, parsed), Judgment(None, error="server error 500")]

    monkeypatch.setattr(check_judge, "judge_many", fake_judge_many)
    check_judge.grade({i: PUZZLE for i in "abc"}, {i: {"answer": i} for i in "abc"})
    assert sent == [("P", "b"), ("P", "c")]
    assert set(check_judge.load(path)) == {"a", "b"}  # the failed call can be retried


def test_several_attempts_can_share_a_puzzle():
    answers = {"a#0": {"answer": RIGHT}, "a#1": {"answer": WRONG}}
    rows = check_judge.summarize({"a": PUZZLE}, answers, {"a#0": verdict(True), "a#1": verdict(False)})
    assert [r["right"] for r in rows] == [True, False]
