"""Read the student's final answer and check it against the answer key.

We ask for a last line like  Answer: Ava=knight, Ben=knave  but any clear final
answer counts: what matters is the content, not the label.

`is_correct` uses the answer key, so it is for evaluation only, never reward.
"""

import re

ANSWER = re.compile(r"\banswer\s*:", re.IGNORECASE)


# Words that mean a line is still reasoning, not a conclusion.
REASONING = re.compile(r"\b(if|suppose|assume|assuming|says?|said|not|cannot|can't|either|or|but|would|could|might|contradict\w*)\b", re.I)


def _read_roles(text, names):
    """Return {name: role} if the text gives each person exactly one role."""
    pair = re.compile(
        rf"\b({'|'.join(map(re.escape, names))})\s*(?:=|:|->|→|\bis\b)\s*(?:an?\s+)?(knight|knave)\b",
        re.IGNORECASE,
    )
    # Hedges such as "Ava=knight or knave" leave a role behind.
    if re.search(r"\b(knight|knave)s?\b", pair.sub("", text), re.IGNORECASE):
        return None
    found = pair.findall(text)
    if len(found) != len(names):
        return None
    by_lowercase = {name.lower(): name for name in names}
    roles = {by_lowercase[name.lower()]: role.lower() for name, role in found}
    return roles if len(roles) == len(names) else None


def parse_answer(text, names):
    """Return {name: role} from the final answer, or None if there is no clear one.

    Uses the text after the last "Answer:". Without that label, it reads the
    closing lines, as long as they state a conclusion rather than reasoning.
    """
    text = re.sub(r"[*_`<>]", "", text.replace("->", "→"))
    markers = list(ANSWER.finditer(text))
    if markers:
        after = text[markers[-1].end():].strip()
        return _read_roles(after.partition("\n")[0], names) or _read_roles(after, names)

    lines = [line for line in text.splitlines() if line.strip()]
    for start in range(len(lines) - 1, -1, -1):
        if REASONING.search(lines[start]):
            return None
        roles = _read_roles("\n".join(lines[start:]), names)
        if roles:
            return roles
    return None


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
