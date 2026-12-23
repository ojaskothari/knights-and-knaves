import pytest

from evaluate import evaluate

NAMES = ["Ava", "Ben"]
PUZZLES = {
    name: {"n_people": n, "names": NAMES, "solution": {"Ava": "knight", "Ben": "knave"}}
    for name, n in [("a", 2), ("b", 2), ("c", 3)]
}
RIGHT, WRONG, UNREADABLE = "Answer: Ava=knight, Ben=knave", "Answer: Ava=knave, Ben=knave", "Hmm."


def row(attempt_id, text, finished=True):
    return {"id": attempt_id, "answer": text, "finished": finished}


def test_each_puzzle_counts_once_however_many_tries():
    answers = [row("a#0", RIGHT), row("a#1", WRONG), row("b#0", RIGHT), row("c#0", WRONG)]
    result = evaluate(PUZZLES, answers)
    assert result["2 people"]["accuracy"] == pytest.approx(0.75)
    assert result["3 people"]["accuracy"] == 0
    assert result["all"]["puzzles"] == 3
    assert result["all"]["accuracy"] == pytest.approx(0.5)


def test_separates_logic_from_readability():
    result = evaluate(PUZZLES, [row("a#0", RIGHT), row("b#0", UNREADABLE, finished=False)])["all"]
    assert result["accuracy"] == pytest.approx(0.5)
    assert result["readable"] == pytest.approx(0.5)
    assert result["accuracy_if_readable"] == pytest.approx(1.0)
    assert result["cut_off"] == pytest.approx(0.5)
