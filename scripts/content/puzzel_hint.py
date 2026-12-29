"""Crossword clues that do not give the answer away; shared by build_taalpuzzel.py and build_voetbal_puzzel.py.

leak(word, text) finds a word in the clue that is (a part of) the answer: "zwembad" <- "bad", "trainer" <- "traint".
Own clues are in puzzel_hints.txt. A word that leaks and has no line there is left out of the puzzle and printed by the
builder, so a new word can never bring a clue with the answer in it.
"""
import re, unicodedata
from pathlib import Path

LITTLE = set("een het van met voor niet aan uit den der dan ook als over door naar onder tot bij men her ver ten".split())

def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))

def common(a, b):
    """Length of the longest piece that is in both words"""
    return max((j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b), default=0)

def leak(word, text):
    w = plain(word)
    for t in re.findall(r"[a-z]{3,}", plain(text or "")):
        if t in LITTLE:
            continue
        n = common(w, t)
        if (n >= (3 if len(w) == 3 else 4 if len(w) <= 6 else 5) or (len(w) >= 5 and t.startswith(w[:4]))
                or ((w.startswith(t) or w.endswith(t)) and len(w) > len(t)) or (len(w) >= 6 and len(t) >= 4 and t in w)):
            return t
    return ""

HINTS = {}
for _line in (Path(__file__).parent / "puzzel_hints.txt").read_text(encoding="utf-8").splitlines():
    if not _line.strip() or _line.startswith("#"):
        continue
    _p = [x.strip() for x in _line.split("|")]
    if _p[0] in HINTS or len(_p) not in (2, 3):
        raise SystemExit(f"puzzel_hints.txt: double word or wrong line: {_line}")
    if len(_p) == 3 and len(re.findall(rf"\b{_p[0]}\b", _p[2], flags=re.I)) != 1:
        raise SystemExit(f"puzzel_hints.txt: '{_p[0]}' must be in its sentence exactly once")
    HINTS[_p[0]] = {"ok": _p[1] == "=", "c": "" if _p[1] in "=-" else _p[1], "v": _p[2] if len(_p) == 3 else ""}

def hint(word):
    return HINTS.get(word, {"ok": False, "c": "", "v": ""})
