from pairs import flip_coins, logic_pattern, make_pairs


def puzzle(*statements):
    return {"statements": [list(s) for s in statements]}


def scored(puzzle_id, *scores):
    return [{"id": f"{puzzle_id}#{k}", "answer": f"{puzzle_id} try {k}", "reasoning": s} for k, s in enumerate(scores)]


ONE = puzzle(("both", 0, 1, False), ("is", 0, False))
TWO = puzzle(("same", 0, 1), ("different", 0, 1))


def test_pattern_ignores_who_speaks_first():
    assert logic_pattern(ONE) == logic_pattern(puzzle(("is", 1, False), ("both", 0, 1, False)))
    assert logic_pattern(ONE) != logic_pattern(puzzle(("is", 1, True), ("both", 0, 1, False)))
    assert logic_pattern(ONE) != logic_pattern(TWO)


def test_pairs_join_the_same_puzzle_and_the_higher_score_wins():
    pairs = make_pairs(scored("a", 9, 8, 3) + scored("b", 2), {"a": ONE, "b": TWO})
    assert {(p["chosen_id"], p["rejected_id"]) for p in pairs} == {("a#0", "a#2"), ("a#1", "a#2")}
    assert all(p["chosen_score"] - p["rejected_score"] >= 2 for p in pairs)


def test_each_pattern_is_capped():
    answers = [a for i in range(10) for a in scored(f"p{i}", 9, 3)] + scored("q", 9, 3)
    puzzles = {f"p{i}": ONE for i in range(10)} | {"q": TWO}
    pairs = make_pairs(answers, puzzles, max_per_pattern=4)
    assert len(pairs) == 5 and sum(p["id"] == "q" for p in pairs) == 1


def test_coin_flip_keeps_the_pairs_and_swaps_half():
    pairs = make_pairs([a for i in range(10) for a in scored(f"p{i}", 9, 3)], {f"p{i}": ONE for i in range(10)})
    flipped = flip_coins(pairs)
    assert [p["id"] for p in flipped] == [p["id"] for p in pairs]
    assert sum(p["chosen_score"] < p["rejected_score"] for p in flipped) == 5
    assert all({p["chosen"], p["rejected"]} == {q["chosen"], q["rejected"]} for p, q in zip(pairs, flipped))
    assert all((p["chosen_score"] == 9) == p["chosen"].endswith("try 0") for p in flipped)
