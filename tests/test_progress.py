import pytest

from progress import cases_checked, summarize


def attempt(step, score, right, reasoning):
    verdict = {"answer_correct": right, "reasoning": reasoning}
    return {"step": step, "score": score, "clear_answer": True, "id": "p",
            "answer": "Answer: Ava=knight, Ben=knave", "verdict": verdict, "cost": 0.001}


def test_averages_each_block_and_leaves_out_failed_calls():
    failed = {"step": 1, "id": "p", "answer": "", "score": None, "clear_answer": False, "verdict": None, "cost": 0}
    attempts = [attempt(0, 0.0, False, 0), attempt(1, 1.0, True, 10), failed, attempt(10, 1.0, True, 10)]
    first, second = summarize(attempts, 10, {"p": ["Ava", "Ben"]})
    assert first["steps"] == "0-9"
    assert first["score"] == pytest.approx(0.5)
    assert first["approved"] == pytest.approx(0.5)
    assert first["clear"] == pytest.approx(2 / 3)
    assert first["failed"] == 1
    assert first["favorite"] == "67% knight/knave"
    assert second["score"] == 1.0


def test_counts_different_cases_only():
    answer = "Case 1: Ava=knight, Ben=knight\n- x\n\nCase 2: Ava=knight, Ben=knave\n\nCase 3: Ava=knight, Ben=knave\n\nOnly case 1 works."
    assert cases_checked(answer) == 2
    assert cases_checked("Answer: Ava=knight, Ben=knave") == 0
