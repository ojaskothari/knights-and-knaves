"""Tests for the 4-person training puzzles. Free."""

import json
from collections import Counter

from make_train_4 import DATA, build, meaning
from puzzles import role_name, solve


def load(name):
    return [json.loads(line) for line in (DATA / f"{name}.jsonl").read_text().splitlines()]


def key(row):
    return meaning([tuple(s) for s in row["statements"]])


def test_same_meaning_in_other_words_or_order_is_caught():
    puzzle = [("is", 1, True), ("same", 0, 2), ("both", 0, 1, True), ("is", 0, False)]
    swapped = [("same", 1, 2), ("is", 0, True), ("both", 0, 1, True), ("is", 1, False)]  # people 0 and 1 trade places
    reworded = [("is", 1, True), ("same", 0, 2), ("both", 0, 1, True), ("if", 0, True, 0, False)]
    different = [("is", 1, True), ("same", 0, 2), ("both", 0, 1, True), ("is", 1, False)]
    assert meaning(puzzle) == meaning(swapped)
    assert meaning(puzzle) != meaning(different)
    assert meaning(reworded) == meaning(puzzle)


def test_no_overlap_with_dev_or_test():
    train = [key(row) for row in load("train_4")]
    assert len(set(train)) == len(train) == 400
    assert not set(train) & {key(row) for name in ("dev", "test") for row in load(name) if row["n_people"] == 4}


def test_keys_are_right_and_no_answer_is_common():
    rows = load("train_4")
    for row in rows:
        (roles,) = solve([tuple(s) for s in row["statements"]])
        assert list(row["solution"].values()) == [role_name(r) for r in roles]
    answers = Counter(tuple(row["solution"].values()) for row in rows)
    assert max(answers.values()) / len(rows) < 0.15
    first_half = sum(row["solution"][row["names"][0]] == "knight" for row in rows)
    assert 0.4 < first_half / len(rows) < 0.6  # stopping after 8 cases works only half the time


def test_file_matches_the_code():
    assert build(count=20) == load("train_4")[:20]
