import argparse
import json
from pathlib import Path

import pytest

from lessons import write_solution
from variety import coverage, read_cases, report

PUZZLE = json.loads(Path("data/train_4.jsonl").read_text().splitlines()[0])
FULL = write_solution([tuple(s) for s in PUZZLE["statements"]], PUZZLE["names"])


def row(answer, k, temperature=0.7):
    return {"temperature": temperature, "id": f"{PUZZLE['id']}#{k}", "answer": answer, "finished": True}


def test_full_solution_has_16_cases_and_no_wrong_steps():
    cases, steps = read_cases(FULL, PUZZLE)
    assert len(cases) == 16
    assert steps and all(steps)


def test_finds_a_wrong_step():
    broken = FULL.replace("contradiction", "fits", 1)
    assert read_cases(broken, PUZZLE)[1].count(False) == 1


@pytest.mark.parametrize("cases, level", [(8, 0), (9, 1), (12, 1), (13, 2), (15, 2), (16, 3)])
def test_coverage_levels_match_the_judge(cases, level):
    assert coverage(cases, 4) == level


def test_report_separates_identical_from_useful_attempts():
    half = FULL.split("\n\nCase 9:")[0] + "\n\n" + FULL.split("\n\n")[-1]
    result = report([row(FULL, k) for k in range(4)] + [row(half if k else FULL, k, 1.0) for k in range(4)],
                    {PUZZLE["id"]: PUZZLE})
    assert (result[0.7]["all_same"], result[0.7]["useful"]) == (1, 0)
    assert (result[1.0]["all_same"], result[1.0]["useful"]) == (0, 1)
    assert result[0.7]["right"] == 1
    assert result[1.0]["cases"] == 10


def test_writing_covers_every_temperature_and_resumes(tmp_path, monkeypatch):
    import student
    from variety import TEMPERATURES, write

    calls = []

    def fake_answer(model, tokenizer, chats, temperature):
        calls.append(temperature)
        return [("text", True)] * len(chats)

    monkeypatch.setattr(student, "load_student", lambda adapter: (None, None))
    monkeypatch.setattr(student, "answer", fake_answer)
    args = argparse.Namespace(file=tmp_path / "out.jsonl", adapter=None, limit=2, temperatures=TEMPERATURES)
    write(args, {"a": {**PUZZLE, "id": "a"}, "b": {**PUZZLE, "id": "b"}})
    assert calls == TEMPERATURES
    lines = args.file.read_text().splitlines()
    assert len(lines) == 24

    args.file.write_text("\n".join(lines[:16]) + "\n")  # as if Colab stopped after two batches
    write(args, {"a": {**PUZZLE, "id": "a"}, "b": {**PUZZLE, "id": "b"}})
    assert calls == TEMPERATURES + [1.0]
    assert args.file.read_text().splitlines() == lines
