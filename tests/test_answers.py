import pytest

from answers import has_clean_format, is_correct, parse_answer

NAMES = ["Ava", "Ben"]
KEY = {"Ava": "knight", "Ben": "knave"}


@pytest.mark.parametrize(
    "text",
    [
        "Reasoning...\nAnswer: Ava=knight, Ben=knave",
        "Answer: Ben=knave, Ava=knight",
        "**Answer:** Ava = Knight, Ben = Knave.",
        "Final answer: Ava is a knight and Ben is a knave",
        "Answer:\n- Ava: knight\n- Ben: knave",
        "Answer: Ava=knave, Ben=knave\nWait, let me check.\nAnswer: Ava=knight, Ben=knave",
        "Answer: Ava=knight, Ben=knave\nSo Ben is a knave because he lied.",
    ],
)
def test_reads_correct_answers(text):
    assert parse_answer(text, NAMES) == KEY
    assert is_correct(text, KEY)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Ava is a knight and Ben is a knave.",  # no "Answer:"
        "Answer: Ava=knight",  # someone is missing
        "Answer: Ava=knight, Ben=knave, Ava=knave",  # contradiction
        "Answer: Ava=knight or knave, Ben=knave",  # hedge
        "Answer: Ava is not a knight, Ben is a knave",
        "Answer: Ava=knight, Ben=knave, Cara=knight",  # invented person
        "Answer: both are knaves",
    ],
)
def test_rejects_unclear_answers(text):
    assert parse_answer(text, NAMES) is None
    assert not is_correct(text, KEY)


def test_wrong_answer_is_read_but_not_correct():
    text = "Answer: Ava=knave, Ben=knave"
    assert parse_answer(text, NAMES) == {"Ava": "knave", "Ben": "knave"}
    assert not is_correct(text, KEY)


@pytest.mark.parametrize(
    "text, clean",
    [
        ("Reasoning...\nAnswer: Ava=knight, Ben=knave", True),
        ("Answer: Ava=knave, Ben=knave", True),  # clean even though it is wrong
        ("**Answer:** Ava=knight, Ben=knave", False),
        ("Answer: Ava=knight", False),
        ("Answer: Ava=knight, Ben=knave\nHope that helps!", False),
        ("Answer: Ava=knave, Ben=knave\nAnswer: Ava=knight, Ben=knave", False),
    ],
)
def test_clean_format(text, clean):
    assert has_clean_format(text, NAMES) is clean
