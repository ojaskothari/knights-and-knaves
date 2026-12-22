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
        "Answer: Ava=<knight>, Ben=<knave>",
        "Answer: Ava=knight\nBen=knave",
        "If Ben is a knight, Ava lied.\nSo the roles are:\nAva=knight, Ben=knave",  # no "Answer:"
        "So, the roles are:\n- Ava is a knight.\n- Ben is a knave.",
        "Evaluating the roles:\n- Ava -> Knight\n- Ben -> Knave",
        "Ava is a knight and Ben is a knave.\nThis fits both statements.",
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
        "If Ava is a knight, then Ben is a knave.",  # reasoning, not a conclusion
        "Suppose Ava is a knight.\nThen Ben is a knave.",
        "Ava says that Ben is a knave.\nAva is a knight.",
        "Ava is a knight.\nBen is a knave.\nBut that is a contradiction, so Ava is a knave.",
        "Ava=knight, Ben=knave\nAnswer: There is no consistent solution.",
        "Answer: Ava=knight",  # someone is missing
        "Answer: Ava=knight, Ben=knave, Ava=knave",  # contradiction
        "Answer: Ava=knight or knave, Ben=knave",  # hedge
        "Answer: Ava is not a knight, Ben is a knave",
        "Answer: Ava=knight, Ben=knave, Cara=knight",  # invented person
        "Answer: both are knaves",
        "Answer: Ava=<knight or knave>, Ben=<knight or knave>",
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
