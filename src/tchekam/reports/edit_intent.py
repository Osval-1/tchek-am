"""Read a correction written in plain words ("the amount was 25 000", "c'était hier").

The reporter checks the list of what we understood and says what is wrong, the way they would
to a person. This turns that into field edits; the existing parsers still validate every value,
so nothing new is trusted. It only reads: no model, no network, nothing logged (the text is
personal data).

Fields: 1 seller numbers, 2 payee names, 3 amount, 4 date, 5 summary (the same numbers the old
"3 25000" form used, which still works).
"""

import re
import unicodedata
from datetime import date, timedelta

from tchekam.reports.flow import parse_details

SELLER, PAYEE, AMOUNT, DATE, SUMMARY = 1, 2, 3, 4, 5

_CLEAR = {
    "remove", "delete", "clear", "erase", "none", "drop", "supprime", "supprimer", "enleve",
    "enlever", "efface", "effacer", "retire", "retirer", "aucun", "aucune", "sans", "pas de",
    "no", "comot", "remove am",
}  # fmt: skip
_AMOUNT_CUES = {
    "amount", "montant", "price", "prix", "paid", "paye", "pay", "sent", "envoye",
    "money", "argent", "sum", "somme", "lost", "perdu", "fcfa", "xaf", "cfa", "francs",
}  # fmt: skip
_DATE_CUES = {"date", "day", "jour", "when", "quand", "yesterday", "hier", "today", "ago"}
_PAYEE_CUE = re.compile(
    r"\b(?:name|nom|payee|beneficiary|beneficiaire|receiver|recipient|account|compte|"
    r"momo name|orange money name)\b"
)
_SUMMARY_CUE = re.compile(
    r"\b(?:summary|resume|story|description|what happened|ce qui s est passe|wetin happen|"
    r"wetin dey happen)\b"
)
# Little words between the cue and the value ("the name was Jean", "le nom est Jean").
_LEADING = re.compile(r"[\s:=,\-]+")
_FILLER_WORD = re.compile(
    r"(?:should be|must be|doit etre|devrait etre|is|was|are|were|be|to|of|on|sur|de|du|d|le|la|"
    r"les|the|a|est|etait|na|dey)(?![a-z])\s*"
)
_CURRENCY_AMOUNT = re.compile(
    r"(?<![\d.,])(\d{1,3}(?:[ .,]\d{3}){1,4}|\d{1,9})\s*(?:f\s*cfa|fcfa|xaf|cfa|frs?|francs?)\b"
)
_DATE_PATTERNS = (
    re.compile(r"\d{4}-\d{1,2}-\d{1,2}", re.ASCII),
    re.compile(r"\d{1,2}[/-]\d{1,2}[/-](?:\d{4}|\d{2})", re.ASCII),
    re.compile(r"[0-9]{1,2}\s+[^\W\d_]+\.?\s+[0-9]{4}"),
)
_RELATIVE_DAYS = (  # longest phrase first
    ("avant hier", 2),
    ("day before yesterday", 2),
    ("yesterday", 1),
    ("hier", 1),
    ("today", 0),
    ("aujourd hui", 0),
    ("this morning", 0),
    ("ce matin", 0),
)


def fold(text: str) -> str:
    """Lower-case and accent-free, one character in for one character out (so offsets match)."""
    out = []
    for char in text:
        base = unicodedata.normalize("NFKD", char)
        base = "".join(c for c in base if not unicodedata.combining(c)) or char
        out.append(base.casefold() if len(base.casefold()) == 1 else char.lower())
    return "".join(out).replace("’", " ").replace("'", " ")


def _words(folded: str) -> set[str]:
    return set(re.findall(r"[a-z]+", folded))


def _after_cue(text: str, folded: str, match: re.Match[str]) -> str:
    """The wording that follows a cue, minus the little linking words."""
    start = match.end()
    while True:
        step = _LEADING.match(folded, start) or _FILLER_WORD.match(folded, start)
        if not step or step.end() == start:
            break
        start = step.end()
    return text[start:].strip(" \t\n.:;\"'«»“”")


def _find_date(text: str, folded: str, today: date) -> str | None:
    for pattern in _DATE_PATTERNS:
        if found := pattern.search(text):
            return found.group()
    for phrase, days in _RELATIVE_DAYS:
        if re.search(rf"(?<![a-z]){phrase}(?![a-z])", folded):
            return (today - timedelta(days=days)).strftime("%d/%m/%Y")
    return None


def _has_clear_word(folded: str) -> bool:
    words = _words(folded)
    return bool(words & {w for w in _CLEAR if " " not in w}) or any(
        phrase in folded for phrase in _CLEAR if " " in phrase
    )


def interpret(text: str, today: date) -> list[tuple[int, str]]:
    """The edits a correction asks for, as (field, value); empty when it names none."""
    folded = fold(text)
    edits: list[tuple[int, str]] = []

    # A name or a summary swallows the rest of the message, so read what comes before first.
    tail: tuple[int, str] | None = None
    head, head_folded = text, folded
    summary = _SUMMARY_CUE.search(folded)
    payee = _PAYEE_CUE.search(folded)
    cue = min((m for m in (summary, payee) if m), key=lambda m: m.start(), default=None)
    if cue is not None:
        field = SUMMARY if cue is summary else PAYEE
        value = _after_cue(text, folded, cue)
        if value and not (_has_clear_word(folded[: cue.end()]) and len(value.split()) <= 2):
            tail = (field, value)
        elif field == PAYEE and _has_clear_word(folded):
            return [(PAYEE, "-")]  # "no name", "remove the payee"
        head, head_folded = text[: cue.start()], folded[: cue.start()]

    words = _words(head_folded)
    numbers, _ = parse_details(head)
    if numbers:
        edits.append((SELLER, " ".join(numbers)))

    when = _find_date(head, head_folded, today)
    if when:
        edits.append((DATE, when))
    elif words & _DATE_CUES and _has_clear_word(head_folded):
        edits.append((DATE, "-"))

    amount_cued = bool(words & _AMOUNT_CUES)
    currency = _CURRENCY_AMOUNT.search(head_folded)
    if amount_cued and _has_clear_word(head_folded) and not numbers and not when:
        edits.append((AMOUNT, "-"))
    elif currency:
        edits.append((AMOUNT, currency.group(1)))
    elif amount_cued:
        amount = parse_details(head)[1]
        if amount is not None:
            edits.append((AMOUNT, str(amount)))

    if tail:
        edits.append(tail)
    # The same text can name the same field twice ("amount 25000 fcfa"): the first reading wins.
    seen: set[int] = set()
    return [e for e in edits if not (e[0] in seen or seen.add(e[0]))]
