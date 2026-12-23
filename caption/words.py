"""Decides whether a caption is fit to draw. The list is blocked.txt, next to this file; without it, only web addresses are blocked."""
import re
import unicodedata
from pathlib import Path

LOOKALIKES = str.maketrans({
    "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b", "@": "a", "$": "s", "!": "i", "|": "i", "\u20ac": "e",
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0443": "y", "\u0445": "x", "\u0456": "i",  # Cyrillic
    "\u043a": "k", "\u043c": "m", "\u0442": "t", "\u043d": "h", "\u0455": "s", "\u0458": "j",
    "\u03b1": "a", "\u03bf": "o", "\u03b5": "e", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03c1": "p", "\u03c4": "t",  # Greek
})
WEB_ADDRESS = re.compile(
    r"https?\b|www\b|\b[a-z0-9-]{2,}\.(com|net|org|info|biz|xyz|top|ru|cn|io|co|me|gg|ly|app|site|online|shop|link|club|live|vip)\b"
    r"|\b[a-z0-9-]{2,}\s?(\.|\bdot\b)\s?(com|net|org)\b")


def plain(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in text if not unicodedata.combining(c) and unicodedata.category(c) != "Cf")


def pattern(entry):
    """'boob' also matches 'booooob', 'b.o.o.b' and 'boobs', but not 'bob'."""
    letters = [(m.group(1), len(m.group())) for m in re.finditer(r"([a-z])\1*", re.sub(r"[^a-z]", "", entry))]
    return r"[\W_]*".join(c + (f"(?:[\\W_]*{c}){{{n - 1},}}" if n > 1 else "+") for c, n in letters)


def load(path):
    try:
        lines = path.read_text(encoding="utf8").splitlines()
    except FileNotFoundError:
        return None
    entries = [plain(l).translate(LOOKALIKES) for l in lines if l.strip() and not l.startswith("#")]
    found = [pattern(e) for e in entries]
    return re.compile(r"(?<![a-z])(?:" + "|".join(p for p in found if p) + r")(?:e?s)?(?![a-z])")


BLOCKED = load(Path(__file__).with_name("blocked.txt"))


def allowed(*parts):
    text = plain(" ".join(p for p in parts if p))
    if WEB_ADDRESS.search(text):
        return False
    if not BLOCKED:
        return True
    # Look inside each run of single letters or of words separately, so 'was sat' isn't read as one word.
    text = text.translate(LOOKALIKES)
    words = re.split(r"\s+", text)
    runs, spelled = [], ""
    for word in words:
        if len(re.sub(r"[^a-z]", "", word)) == 1:
            spelled += word
        elif spelled:
            runs.append(spelled)
            spelled = ""
    runs.append(spelled)
    return not any(match_words(t) for t in [text, *runs])


def match_words(text):
    # A match may use punctuation inside a word, but spaces only where the list has them.
    for m in BLOCKED.finditer(text):
        if " " not in m.group() or squash(m.group()) in PHRASES:
            return True
    return False


def squash(text):
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[^a-z ]", "", text)).strip()


PHRASES = set()
if BLOCKED:
    PHRASES = {squash(plain(l).translate(LOOKALIKES)) for l in Path(__file__).with_name("blocked.txt").read_text(encoding="utf8").splitlines()
               if " " in l.strip() and not l.startswith("#")}
    PHRASES |= {p + "s" for p in PHRASES}
