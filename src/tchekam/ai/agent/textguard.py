"""Deterministic backstop for model-written reply text.

The prompt tells the model how to talk; this module is what stays true even if it ignores the
prompt. A rejected text never reaches the user: the turn falls back to reviewed copy.

What the model may not say, in code rather than in a prompt:
- a verdict about a number, person or offer (verdicts come from the reviewed tool results);
- a label for a person ("scammer"), in any of the three languages (PRD rule R1/R3);
- a link, a phone number or an account number (it could be invented);
- a numbered menu or a "reply 1" instruction (the point of this agent is to talk).
"""

import re
import unicodedata

MAX_CHARS = 1200

_URL = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|cm|net|org|io|me|app|info|xyz)\b")
# Separators between digit groups are collapsed first, so "677 12 34 56" counts as one number.
_SEP_BETWEEN_DIGITS = re.compile(r"(?<=\d)[\s.\-]+(?=\d)")
_LONG_NUMBER = re.compile(r"\+?\d{8,}")
_MENU_LINE = re.compile(r"(?m)^\s*(?:[-*•]\s*)?\d{1,2}\s*[.)\]:]\s+\S")
_NUMERIC_INSTRUCTION = re.compile(
    r"\b(?:reply|answer|type|send|enter|tape[rz]?|envoy[ez]+|repond[ez]*|tapez|ecri[rv][ez]*)"
    r"\s+(?:with\s+|avec\s+|le\s+)?(?:number\s+|numero\s+|no\.?\s*)?[0-9]\b"
)
_LABELS = re.compile(
    r"\b(?:scammers?|fraudsters?|criminals?|crooks?|thie(?:f|ves)|swindlers?|"
    r"yahoo ?boys?|419|arnaqueu(?:rs?|ses?)|escrocs?|fraudeu(?:rs?|ses?)|"
    r"voleu(?:rs?|ses?)|bandits?|brigands?|crapules?|menteurs?)\b"
)
_VERDICTS = re.compile(
    r"(?:safe to (?:pay|send|trust|buy)|"
    r"(?:is|are|seems?|looks?) (?:totally |completely |perfectly )?"
    r"(?:safe|legit|legitimate|genuine|trustworthy|reliable)|not (?:a )?scam|no scam|"
    r"(?:c est|est|semble|parait) (?:sur|fiable|legitime|honnete)|pas (?:une )?arnaque|"
    r"sans risque|risk[- ]?free|guarantee[sd]?|garanti(?:e|s)?|100 ?%|"
    r"no be (?:scam|417|419)|e safe|dem no be thief)"
)
_VERDICT_EMOJI = re.compile("[\U0001f7e2\U0001f534\U0001f7e0\U0001f7e1]")


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return stripped.casefold().replace("’", "'").replace("'", " ")


def violation(text: str) -> str | None:
    """Return the name of the first rule the text breaks, or None when it may be sent."""
    if not text.strip():
        return "empty"
    if len(text) > MAX_CHARS:
        return "too_long"
    if _VERDICT_EMOJI.search(text):
        return "verdict_marker"
    folded = _fold(text)
    if _URL.search(folded):
        return "link"
    if _LONG_NUMBER.search(_SEP_BETWEEN_DIGITS.sub("", folded)):
        return "long_number"
    if _MENU_LINE.search(text):
        return "menu"
    if _NUMERIC_INSTRUCTION.search(folded):
        return "numeric_instruction"
    if _LABELS.search(folded):
        return "label"
    if _VERDICTS.search(folded):
        return "verdict"
    return None
