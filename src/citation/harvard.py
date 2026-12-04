"""Harvard (as in Cite Them Right): a reference for a list of references"""
from markupsafe import Markup, escape

from .common import (KINDS, doi_address, end_sentence, ends_with_mark, italic,
                     italic_sentence, page_range, place_and_publisher, single_quoted,
                     thesis_kind)
from .names import inverted_initials, join_list, parse_names

# more authors than this: the first one and et al.
MAX_AUTHORS = 3


def join_authors(text):
    """Martin, R.C. and Fowler, M."""
    names = [inverted_initials(name, spaced=False) for name in parse_names(text)]
    if len(names) > MAX_AUTHORS:
        return names[0] + " et al."
    return join_list(names, " and ", " and ")


def _pages(fields):
    return f"pp. {page_range(fields['pages'])}" if fields.get("pages") else ""


def _article(fields):
    source = Markup(", ") + italic(fields["journal"])
    if fields.get("volume"):
        source += ", " + fields["volume"]
        if fields.get("number"):
            source += f"({fields['number']})"
    elif fields.get("number"):
        source += f", no. {fields['number']}"
    if fields.get("pages"):
        source += ", " + _pages(fields)
    return source + Markup(".")


def _part(fields):
    source = Markup(", in ")
    if fields.get("editor"):
        many = len(parse_names(fields["editor"])) > 1
        source += f"{join_authors(fields['editor'])} ({'eds' if many else 'ed.'}) "
    source += italic_sentence(fields["booktitle"])
    publication = ", ".join(part for part in (place_and_publisher(fields), _pages(fields)) if part)
    if publication:
        source += " " + end_sentence(publication)
    return source


def _book(reference):
    fields = reference.fields
    details = []
    if fields.get("edition"):
        details.append(f"{fields['edition']} edn.")
    if reference.entry_type == "inbook":
        details.append(", ".join(part for part in (f"Chapter {fields['chapter']}", _pages(fields))
                                 if part) + ".")
    if reference.entry_type == "proceedings" and fields.get("volume"):
        details.append(f"Vol. {fields['volume']}.")
    if fields.get("series"):
        details.append(end_sentence(fields["series"]))
    if reference.entry_type == "techreport":
        details.append(f"Report no. {fields['number']}." if fields.get("number")
                       else "Technical report.")
    if KINDS[reference.entry_type] == "thesis":
        details.append(thesis_kind(reference.entry_type, "Master’s thesis.", "PhD thesis."))
        details.append(end_sentence(fields["school"]))
    if reference.entry_type == "unpublished":
        details.append("Unpublished manuscript.")
    if fields.get("howpublished"):
        details.append(end_sentence(fields["howpublished"]))
    if place_and_publisher(fields) and KINDS[reference.entry_type] != "thesis":
        details.append(end_sentence(place_and_publisher(fields)))
    return [escape(detail) for detail in details]


def _lead(fields, year):
    """'Martin, R. (2008)' or 'Roe, R. (ed.) (2008)'; None without authors and editors"""
    if fields.get("author"):
        return f"{join_authors(fields['author'])} {year}"
    if fields.get("editor"):
        many = len(parse_names(fields["editor"])) > 1
        return f"{join_authors(fields['editor'])} ({'eds' if many else 'ed.'}) {year}"
    return None


def to_harvard(reference):
    """
    Martin, R.C. and Fowler, M. (2008) ‘Clean Code’, Journal of Software,
    3(2), pp. 10–20. Articles and parts of books have their titles in quotes,
    other works in italics. Without authors the title comes first.
    """
    fields = reference.fields
    year = f"({fields['year']})" if fields.get("year") else "(no date)"
    kind = KINDS[reference.entry_type]
    title = fields.get("title", "").rstrip()
    shown = (single_quoted(title) if kind in ("article", "part") else italic(title)) \
        if title else Markup("")

    lead = _lead(fields, year)
    if lead is not None:
        text = escape(lead) + (Markup(" ") + shown if title else Markup(""))
    else:
        text = (shown + Markup(" ") if title else Markup("")) + escape(year)

    if kind == "article":
        parts = [text + _article(fields)]
    elif kind == "part":
        parts = [text + _part(fields)]
    else:
        title_last = lead is not None and title and ends_with_mark(title)
        parts = [text + ("" if title_last else Markup("."))] + _book(reference)

    if fields.get("note"):
        parts.append(escape(end_sentence(fields["note"])))
    if fields.get("doi"):
        parts.append(escape(f"Available at: {doi_address(fields['doi'])}"))
    elif fields.get("url"):
        parts.append(escape(f"Available at: {fields['url']}"))
    return Markup(" ").join(parts)
