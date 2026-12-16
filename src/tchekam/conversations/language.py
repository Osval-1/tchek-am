"""Guess French, English or Cameroonian Pidgin from how someone writes.

This is only for the first message, so a new user never has to pick from a list. It is
deliberately cautious: when the evidence is thin (a bare phone number, an emoji, "ok") it says
None and the bot just asks, in words, which language they prefer.
"""

import re
import unicodedata

FR, EN, PCM = "fr", "en", "pcm"

# Words that are French and not English (accents are folded before matching).
_FR_WORDS = frozenset(
    "bonjour bonsoir salut merci svp stp je j tu vous nous est sont une des les pour avec dans "
    "sur pas mon ma mes cette ce ca c qui que quoi comment pourquoi quel quelle voudrais veux "
    "peux pouvez peut aide aidez arnaque numero verifier verifiez signaler escroquerie "
    "envoye recu argent paiement vendeur acheteur oui non bien tres aussi mais ou donc "
    "suis ai ete etre faire fait lundi mardi besoin vraiment pourriez voulez".split()
)
# Words that are English and not French.
_EN_WORDS = frozenset(
    "hello hi hey the is are was were can could you your this that these those please what how "
    "why who where when my me we it its i m i am and or but for with from to of in on at have "
    "has had do does did not no yes thanks thank want need check number scam report help "
    "message photo seller buyer money payment sent received would should will just".split()
)
# Pidgin carries English words, so only words that are not ordinary English count here.
_PCM_WORDS = frozenset(
    "wetin abeg wahala sabi sef sha una wuna oga pikin dey wey abi na dem di wan fit comot "
    "chop gist naija nko shey abeg wuna dis dat dia make-we".split()
)
_PCM_PHRASES = ("how far", "no wahala", "i dey", "you dey", "na so", "e don", "make we", "wetin")

_NAMES = {
    FR: ("francais", "french"),
    EN: ("english", "anglais"),
    PCM: ("pidgin", "pcm", "pigin", "pidjin", "pidgin english", "camfranglais"),
}


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return stripped.casefold().replace("’", "'")


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z]+", _fold(text))


def explicit_language(text: str | None) -> str | None:
    """A language named in the text ("english please", "en français"), if exactly one."""
    folded = _fold(text)
    found = {
        lang
        for lang, names in _NAMES.items()
        for name in names
        if re.search(rf"(?<![a-z]){re.escape(name)}(?![a-z])", folded)
    }
    # "pidgin english" names Pidgin, not English.
    if PCM in found:
        found.discard(EN)
    return found.pop() if len(found) == 1 else None


def detect_language(text: str | None) -> str | None:
    """Return 'fr', 'en' or 'pcm' when the wording makes it clear, else None."""
    if not text or not text.strip():
        return None
    if named := explicit_language(text):
        return named
    folded = _fold(text)
    words = _words(text)
    if not words:
        return None
    fr = sum(w in _FR_WORDS for w in words) + sum(c in "çœ" for c in folded)
    # Accents that never occur in English are a strong French signal (é was folded away).
    fr += 2 * len(re.findall(r"[éèêàçùîôâû]", text.casefold()))
    en = sum(w in _EN_WORDS for w in words)
    pcm = sum(w in _PCM_WORDS for w in words if w not in {"na", "di", "wan", "fit", "dem"})
    pcm += sum(phrase in folded for phrase in _PCM_PHRASES)
    # Pidgin shares most of its vocabulary with English: one clear Pidgin marker decides it.
    if pcm >= 1 and pcm >= fr:
        return PCM
    best, runner_up = sorted((fr, en), reverse=True)
    if best == 0 or best == runner_up:
        return None
    return FR if fr > en else EN
