"""Read the student's final answer and check it against the answer key.

Expected last line:  Answer: Ava=knight, Ben=knave

`is_correct` uses the answer key, so it is for evaluation only, never reward.
"""

import re

ANSWER = re.compile(r"\banswer\s*:", re.IGNORECASE)


def parse_answer(text, names):
    """Return {name: role} from the last "Answer:", or None if it is unclear.

    Forgiving about style (bold, "Ava: knight", "Ava is a knight", one person
    per line), but each person must get exactly one role.
    """
    text = re.sub(r"[*_`]", "", text)
    markers = list(ANSWER.finditer(text))
    if not markers:
        return None
    after = text[markers[-1].end():]
    first_line, _, later_lines = after.partition("\n")
    answer = first_line if first_line.strip() else later_lines

    pair = re.compile(
        rf"\b({'|'.join(map(re.escape, names))})\s*(?:=|:|\bis\b)\s*(?:an?\s+)?(knight|knave)\b",
        re.IGNORECASE,
    )
    # Hedges such as "Ava=knight or knave" leave a role behind.
    if re.search(r"\b(knight|knave)s?\b", pair.sub("", answer), re.IGNORECASE):
        return None
    found = pair.findall(answer)
    if len(found) != len(names):
        return None
    by_lowercase = {name.lower(): name for name in names}
    result = {by_lowercase[name.lower()]: role.lower() for name, role in found}
    return result if len(result) == len(names) else None


def has_clean_format(text, names):
    """Is there exactly one answer line, last, in exactly the expected style?"""
    lines = text.strip().splitlines()
    if not lines or len(ANSWER.findall(text)) != 1:
        return False
    if not re.fullmatch(r"Answer: \w+=(knight|knave)(, \w+=(knight|knave))*", lines[-1].strip()):
        return False
    return parse_answer(text, names) is not None


def is_correct(text, solution):
    """Does the final answer match the key for every person?"""
    return parse_answer(text, list(solution)) == solution
