"""
The names of authors and editors as BibTeX writes them, read into their parts
and written as each citation style wants.

BibTeX accepts a name as "First von Last", "von Last, First" or
"von Last, Jr, First", and several names are separated by "and". A name in
braces, such as {ACME Inc.}, is the name of an organization and is not split.
"""
from typing import NamedTuple


class Name(NamedTuple):
    first: str
    von: str
    last: str
    jr: str


def _words(text, separator=None):
    """
    The words of the text, or its parts between commas when separator is ",".
    Spaces and commas inside braces do not separate.
    """
    parts, current, depth = [], "", 0
    for char in text:
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(depth - 1, 0)
        if depth == 0 and (char == separator or (separator is None and char.isspace())):
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [part.strip() for part in parts if part.strip()] if separator is None \
        else [part.strip() for part in parts]


def _is_lower(word):
    """The words of von (van, de, ...) start with a small letter"""
    return word[0].islower()


def _in_braces(text):
    """True when the whole text is one pair of braces: {ACME Inc.}"""
    if not (text.startswith("{") and text.endswith("}")):
        return False
    depth = 0
    for index, char in enumerate(text):
        depth += {"{": 1, "}": -1}.get(char, 0)
        if depth == 0 and index < len(text) - 1:
            return False
    return True


def split_names(text):
    """'Martin, Robert and Fowler, Martin' -> ['Martin, Robert', 'Fowler, Martin']"""
    names, current = [], []
    for word in _words(text):
        if word == "and":
            names.append(" ".join(current))
            current = []
        else:
            current.append(word)
    names.append(" ".join(current))
    return [name for name in names if name]


def parse_name(text):
    """Martin, Robert C. -> Name(first='Robert C.', von='', last='Martin', jr='')"""
    text = " ".join(_words(text))
    if _in_braces(text):
        return Name("", "", text[1:-1], "")
    parts = _words(text, ",")
    if len(parts) == 1:
        words = _words(parts[0])
        if len(words) == 1:
            return Name("", "", words[0], "")
        lower = [index for index, word in enumerate(words[:-1]) if _is_lower(word)]
        if not lower:
            return Name(" ".join(words[:-1]), "", words[-1], "")
        return Name(" ".join(words[:lower[0]]), " ".join(words[lower[0]:lower[-1] + 1]),
                    " ".join(words[lower[-1] + 1:]), "")
    words = _words(parts[0])
    von = 0
    while von < len(words) - 1 and _is_lower(words[von]):
        von += 1
    jr = parts[1] if len(parts) > 2 else ""
    return Name(parts[-1], " ".join(words[:von]), " ".join(words[von:]), jr)


def parse_names(text):
    return [parse_name(name) for name in split_names(text or "")]


def _initial(word):
    """Robert -> R., Jean-Paul -> J.-P., {\\"A}sa -> {\\"A}."""
    initials = []
    for part in word.split("-"):
        if not part:
            continue
        if part.startswith("{"):
            depth = 0
            for index, char in enumerate(part):
                depth += {"{": 1, "}": -1}.get(char, 0)
                if depth == 0:
                    initials.append(part[:index + 1] + ".")
                    break
            else:
                initials.append(part + ".")
        else:
            initials.append(part[0] + ".")
    return "-".join(initials)


def initials(first, spaced=True):
    """Robert Cecil -> R. C. (or R.C. when not spaced)"""
    return (" " if spaced else "").join(_initial(word) for word in _words(first))


def _surname(name):
    return " ".join(part for part in (name.von, name.last) if part)


def _inverted(name, given):
    text = _surname(name)
    if given:
        text += f", {given}"
    return text + (f", {name.jr}" if name.jr else "")


def _natural(name, given):
    text = " ".join(part for part in (given, _surname(name)) if part)
    return text + (f", {name.jr}" if name.jr else "")


def inverted_full(name):
    """Martin, Robert C."""
    return _inverted(name, name.first)


def inverted_initials(name, spaced=True):
    """Martin, R. C. (or Martin, R.C. when not spaced)"""
    return _inverted(name, initials(name.first, spaced))


def natural_full(name):
    """Robert C. Martin"""
    return _natural(name, name.first)


def natural_initials(name):
    """R. C. Martin"""
    return _natural(name, initials(name.first))


def join_list(texts, two, last):
    """['A', 'B'] -> 'A{two}B'; ['A', 'B', 'C'] -> 'A, B{last}C'"""
    if len(texts) <= 1:
        return "".join(texts)
    if len(texts) == 2:
        return texts[0] + two + texts[1]
    return ", ".join(texts[:-1]) + last + texts[-1]
