"""Chicago (17th edition, notes and bibliography): an entry of a bibliography"""
from markupsafe import Markup, escape

from .common import (KINDS, doi_address, end_sentence, italic, italic_sentence, join,
                     page_range, place_and_publisher, quoted, thesis_kind)
from .names import inverted_full, join_list, natural_full, parse_names

# more authors than this: the first seven and et al.
MAX_AUTHORS = 10
SHOWN_AUTHORS = 7


def join_authors(text):
    """Martin, Robert C., and Martin Fowler"""
    names = parse_names(text)
    shown = names if len(names) <= MAX_AUTHORS else names[:SHOWN_AUTHORS]
    texts = [inverted_full(shown[0])] + [natural_full(name) for name in shown[1:]]
    if len(names) > MAX_AUTHORS:
        return ", ".join(texts) + ", et al."
    return join_list(texts, ", and ", ", and ")


def _edited_by(editor):
    names = [natural_full(name) for name in parse_names(editor)]
    return "edited by " + join_list(names, " and ", ", and ")


def _publication(fields, year):
    """Address: Publisher, 2008."""
    place = place_and_publisher(fields) or fields.get("howpublished", "")
    return escape(end_sentence(", ".join(part for part in (place, year) if part)))


def _article(fields, year):
    source = italic(fields["journal"])
    if fields.get("volume"):
        source += " " + fields["volume"]
    if fields.get("number"):
        source += ", no. " + fields["number"]
    source += f" ({year})"
    if fields.get("pages"):
        source += ": " + page_range(fields["pages"])
    return [source + Markup(".")]


def _part(fields, year):
    source = Markup("In ") + italic(fields["booktitle"])
    if fields.get("editor"):
        source += ", " + _edited_by(fields["editor"])
    if fields.get("pages"):
        source += ", " + page_range(fields["pages"])
    return [source + Markup("."), _publication(fields, year)]


def _book(entry_type, fields, year):
    details = []
    if fields.get("edition"):
        details.append(f"{fields['edition']} ed.")
    if entry_type == "inbook":
        chapter = f"Chap. {fields['chapter']}"
        if fields.get("pages"):
            chapter += f", {page_range(fields['pages'])}"
        details.append(chapter + ".")
    if entry_type == "proceedings" and fields.get("volume"):
        details.append(f"Vol. {fields['volume']}.")
    if fields.get("series"):
        details.append(end_sentence(fields["series"]))
    if entry_type == "techreport":
        details.append(join(["Technical Report", fields.get("number")]) + Markup("."))
    return [escape(detail) for detail in details] + [_publication(fields, year)]


def _body(reference, year):
    fields = reference.fields
    kind = KINDS[reference.entry_type]
    if kind == "article":
        return _article(fields, year)
    if kind == "part":
        return _part(fields, year)
    if kind == "thesis":
        degree = thesis_kind(reference.entry_type, "Master’s thesis", "PhD diss.")
        return [escape(end_sentence(", ".join(
            part for part in (degree, fields.get("school"), year) if part)))]
    if kind == "unpublished":
        return [escape(end_sentence(f"Unpublished manuscript, {year}"))]
    return _book(reference.entry_type, fields, year)


def to_chicago(reference):
    """
    Martin, Robert C., and Martin Fowler. “Clean Code.” Journal of Software 3,
    no. 2 (2008): 10–20. Articles, papers, chapters of collections, theses
    and manuscripts have their titles in quotes, other works in italics.
    """
    fields = reference.fields
    year = fields.get("year") or "n.d."
    parts = []
    if fields.get("author"):
        parts.append(escape(end_sentence(join_authors(fields["author"]))))
    elif fields.get("editor"):
        many = len(parse_names(fields["editor"])) > 1
        parts.append(escape(f"{join_authors(fields['editor'])}, {'eds.' if many else 'ed.'}"))
    if fields.get("title"):
        if KINDS[reference.entry_type] in ("article", "part", "thesis", "unpublished"):
            parts.append(quoted(fields["title"], "."))
        else:
            parts.append(italic_sentence(fields["title"]))
    parts += _body(reference, year)
    if fields.get("note"):
        parts.append(escape(end_sentence(fields["note"])))
    if fields.get("doi"):
        parts.append(escape(end_sentence(doi_address(fields["doi"]))))
    elif fields.get("url"):
        parts.append(escape(end_sentence(fields["url"])))
    return Markup(" ").join(parts)
