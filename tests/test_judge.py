"""Tests for the judge's code using a local fake API, so they cost nothing.

They don't show whether Claude judges well; that needs real calls.
"""

import json

import anthropic
import httpx2
import pytest

from judge import MODEL, Verdict, judge, judge_many, score_verdict

GOOD = {
    "own_solution": [{"name": "Ava", "role": "knight"}, {"name": "Ben", "role": "knave"}],
    "main_mistake": "none",
    "reasoning": "sound",
    "answer_correct": True,
}


def reply(text, stop_reason="end_turn"):
    return httpx2.Response(200, json={
        "id": "msg_test", "type": "message", "role": "assistant", "model": MODEL,
        "content": [
            {"type": "thinking", "thinking": "", "signature": "x"},
            {"type": "text", "text": text},
        ],
        "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 1000, "output_tokens": 2000},
    })


def error(status):
    return httpx2.Response(status, json={"type": "error", "error": {"type": "test_error", "message": "test"}})


def fake_client(handler):
    transport = httpx2.MockTransport(handler)
    return anthropic.Anthropic(api_key="test", max_retries=0, http_client=httpx2.Client(transport=transport))


@pytest.mark.parametrize(
    "reasoning, answer_correct, score",
    [("sound", True, 1.0), ("partly_sound", True, 0.8), ("unsound", True, 0.3),
     ("sound", False, 0.4), ("partly_sound", False, 0.2), ("unsound", False, 0.0)],
)
def test_score(reasoning, answer_correct, score):
    verdict = Verdict(**{**GOOD, "reasoning": reasoning, "answer_correct": answer_correct})
    assert score_verdict(verdict) == pytest.approx(score)


def test_reads_the_verdict_and_cost():
    result = judge(fake_client(lambda request: reply(json.dumps(GOOD))), "puzzle", "work")
    assert result.score == pytest.approx(1.0)
    assert result.verdict.own_solution[1].role == "knave"
    assert result.cost == pytest.approx(0.0011)


def test_sends_only_the_puzzle_and_the_work():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return reply(json.dumps(GOOD))

    judge(fake_client(handler), "PUZZLE TEXT", "STUDENT TEXT")
    assert sent[0]["model"] == MODEL
    assert sent[0]["messages"] == [{
        "role": "user",
        "content": "<puzzle>\nPUZZLE TEXT\n</puzzle>\n\n<student_work>\nSTUDENT TEXT\n</student_work>",
    }]


@pytest.mark.parametrize(
    "response",
    [error(429), error(500), error(529), reply('{"own_solution": [', "max_tokens"),
     reply(json.dumps(GOOD), "refusal")],
)
def test_failed_calls_have_no_score(response):
    result = judge(fake_client(lambda request: response), "puzzle", "work")
    assert result.score is None
    assert result.error


@pytest.mark.parametrize("status", [400, 401, 403])
def test_problems_that_affect_every_call_stop_the_run(status):
    with pytest.raises(anthropic.APIStatusError):
        judge(fake_client(lambda request: error(status)), "puzzle", "work")


def test_judge_many_keeps_order():
    def handler(request):
        right = "work 1" in json.loads(request.content)["messages"][0]["content"]
        return reply(json.dumps({**GOOD, "answer_correct": right}))

    results = judge_many(fake_client(handler), [("p", f"work {i}") for i in range(3)])
    assert [r.verdict.answer_correct for r in results] == [False, True, False]
