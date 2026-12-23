import pytest

from progress import summarize


def attempt(step, score, right, reasoning):
    verdict = {"answer_correct": right, "reasoning": reasoning}
    return {"step": step, "score": score, "clear_answer": True, "verdict": verdict, "cost": 0.001}


def test_averages_each_block_and_leaves_out_failed_calls():
    failed = {"step": 1, "score": None, "clear_answer": False, "verdict": None, "cost": 0}
    first, second = summarize([attempt(0, 0.0, False, 0), attempt(1, 1.0, True, 10), failed, attempt(10, 1.0, True, 10)], 10)
    assert first["steps"] == "0-9"
    assert first["score"] == pytest.approx(0.5)
    assert first["approved"] == pytest.approx(0.5)
    assert first["clear"] == pytest.approx(2 / 3)
    assert first["failed"] == 1
    assert second["score"] == 1.0
