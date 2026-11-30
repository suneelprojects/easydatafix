"""Strict English cardinal integers for explicitly opted-in numeric rules."""

import re

_ONES = {
    word: value
    for value, word in enumerate("one two three four five six seven eight nine".split(), start=1)
}
_SMALL = {
    **_ONES,
    **dict(
        zip(
            (
                "ten eleven twelve thirteen fourteen fifteen sixteen " "seventeen eighteen nineteen"
            ).split(),
            range(10, 20),
        )
    ),
}
_TENS = dict(
    zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10))
)
_SCALES = {
    "thousand": 10**3,
    "million": 10**6,
    "billion": 10**9,
    "trillion": 10**12,
    "quadrillion": 10**15,
    "quintillion": 10**18,
}
_HYPHENATED = re.compile(r"\b(" + "|".join(_TENS) + r")-(" + "|".join(_ONES) + r")\b")


def _under_hundred(tokens: list[str]) -> int | None:
    if len(tokens) == 1:
        return _SMALL.get(tokens[0], _TENS.get(tokens[0]))
    if len(tokens) == 2 and tokens[0] in _TENS and tokens[1] in _ONES:
        return _TENS[tokens[0]] + _ONES[tokens[1]]
    return None


def _group(tokens: list[str]) -> int | None:
    """Parse one nonzero group between one and nine hundred ninety-nine."""
    if len(tokens) >= 2 and tokens[0] in _ONES and tokens[1] == "hundred":
        total = _ONES[tokens[0]] * 100
        tail = tokens[2:]
        if not tail:
            return total
        if tail[0] == "and":
            tail = tail[1:]
        remainder = _under_hundred(tail)
        return total + remainder if remainder is not None else None
    return _under_hundred(tokens)


def parse_english_integer(text: str) -> int | None:
    """Parse a whole English cardinal phrase, returning None for unsupported syntax.

    Accept short-scale names through quintillion, a leading minus/negative,
    tens-unit hyphens, and British 'and'. Never guess spelling, drop unknown
    tokens, or accept mixed digits, decimals, currencies or Indian scale words.
    """
    if len(text) > 512:
        return None
    text = text.strip().casefold()
    text = _HYPHENATED.sub(r"\1 \2", text)
    if not re.fullmatch(r"[a-z]+(?:\s+[a-z]+)*", text):
        return None
    tokens = text.split()
    sign = 1
    if tokens[0] in {"minus", "negative"}:
        sign = -1
        tokens = tokens[1:]
    if tokens == ["zero"]:
        return 0
    total = 0
    start = 0
    previous_scale = 10**21
    for index, token in enumerate(tokens):
        if token not in _SCALES:
            continue
        scale = _SCALES[token]
        coefficient = _group(tokens[start:index])
        if scale >= previous_scale or coefficient is None:
            return None
        total += coefficient * scale
        previous_scale = scale
        start = index + 1
    tail = tokens[start:]
    if not tail:
        return sign * total if total else None
    if total and tail[0] == "and":
        remainder = _under_hundred(tail[1:])
    else:
        remainder = _group(tail)
    return sign * (total + remainder) if remainder is not None else None
