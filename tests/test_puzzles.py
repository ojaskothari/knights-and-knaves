import json
import random
from collections import Counter

import pytest

from make_data import DATA_DIR, build
from puzzles import is_true, possible_statements, random_statements, solve, statement_text, structure


@pytest.fixture(scope="module")
def splits():
    return build()


def test_solves_the_example_in_info_md():
    # Ava: "Ben is a knave."  Ben: "Ava and I are both knights."
    assert solve([("is", 1, False), ("both", 0, 1, True)]) == [(True, False)]


def test_finds_puzzles_with_no_solution_or_several():
    assert solve([("is", 0, False), ("is", 0, True)]) == []  # "I am a knave"
    assert len(solve([("is", 1, True), ("is", 0, True)])) == 2


@pytest.mark.parametrize(
    "statement, truth",  # truth for (knight, knight), (knight, knave), (knave, knight), (knave, knave)
    [
        (("is", 0, True), [True, True, False, False]),
        (("same", 0, 1), [True, False, False, True]),
        (("different", 0, 1), [False, True, True, False]),
        (("both", 0, 1, False), [False, False, False, True]),
        (("at_least", 0, 1, False), [False, True, True, True]),
        (("if", 0, True, 1, True), [True, False, True, True]),
    ],
)
def test_statement_truth_tables(statement, truth):
    cases = [(True, True), (True, False), (False, True), (False, False)]
    assert [is_true(statement, roles) for roles in cases] == truth


@pytest.mark.parametrize(
    "statement, text",
    [
        (("is", 1, False), "Ben is a knave."),
        (("same", 0, 1), "Ben and I are the same type."),
        (("different", 1, 2), "Ben and Cara are different types."),
        (("both", 0, 1, True), "Ben and I are both knights."),
        (("at_least", 0, 1, False), "At least one of Ben and me is a knave."),
        (("if", 1, True, 0, False), "If Ben is a knight, then I am a knave."),
    ],
)
def test_statement_wording(statement, text):
    assert statement_text(statement, 0, ["Ava", "Ben", "Cara"]) == text


def test_structure_ignores_names_and_order():
    a = [("is", 1, False), ("both", 0, 1, True)]
    swapped = [("both", 0, 1, True), ("is", 0, False)]
    assert structure(a) == structure(swapped)
    assert structure(a) != structure([("is", 1, True), ("both", 0, 1, True)])


@pytest.mark.parametrize("n", [2, 3, 4, 5])
def test_generated_puzzles_have_one_solution(n):
    rng = random.Random(n)
    for _ in range(100):
        statements = random_statements(n, rng)
        assert len(solve(statements)) == 1
        assert all(s in possible_statements(i, n) for i, s in enumerate(statements))


def test_every_dataset_answer_key_is_right(splits):
    for row in (row for rows in splits.values() for row in rows):
        roles = tuple(row["solution"][name] == "knight" for name in row["names"])
        statements = [tuple(s) for s in row["statements"]]
        assert solve(statements) == [roles]
        for i, statement in enumerate(statements):
            assert is_true(statement, roles) == roles[i]  # knights true, knaves false
            assert statement_text(statement, i, row["names"]) in row["puzzle"]


def test_no_structure_is_shared_between_splits(splits):
    keys = {s: {structure([tuple(x) for x in r["statements"]]) for r in rows} for s, rows in splits.items()}
    assert not keys["train"] & keys["test"]
    assert not keys["train"] & keys["dev"]
    assert not keys["dev"] & keys["test"]
    assert len(keys["test"]) == len(splits["test"])  # no repeats inside the test set


def test_no_single_answer_dominates(splits):
    # Otherwise the student could score well by always giving the same answer.
    for split, n in [("train", 2), ("train", 3), ("test", 3), ("test", 4)]:
        answers = Counter(tuple(r["solution"].values()) for r in splits[split] if r["n_people"] == n)
        assert max(answers.values()) / sum(answers.values()) < 0.45, (split, n, answers)


def test_saved_files_match_the_generator(splits):
    for split, rows in splits.items():
        saved = [json.loads(line) for line in (DATA_DIR / f"{split}.jsonl").read_text().splitlines()]
        assert saved == rows
