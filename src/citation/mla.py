"""MLA (9th edition): an entry of a list of works cited"""
from markupsafe import Markup, escape

from .common import (KINDS, doi_address, end_sentence, italic, italic_sentence, page_range,
                     publisher_of, quoted, thesis_kind)
from .names import inverted_full, natural_full, parse_names

# more authors than this: the first one and et al.
MAX_AUTHORS = 2


def join_authors(text):
    """Martin, Robert C., and Martin Fowler; three or more: Martin, Robert C., et al."""
    names = parse_names(text)
    if len(names) > MAX_AUTHORS:
        return inverted_full(names[0]) + ", et al."
    if len(names) == 2:
        return f"{inverted_full(names[0])}, and {natural_full(names[1])}"
    return inverted_full(names[0]) if names else ""


def _edited_by(text):
    names = [natural_full(name) for name in parse_names(text)]
    if len(names) > MAX_AUTHORS:
        return f"edited by {names[0]} et al."
    return "edited by " + " and ".join(names)


def _pages(fields):
    pages = page_range(fields["pages"]) if fields.get("pages") else ""
    return f"{'pp' if '–' in pages else 'p'}. {pages}" if pages else ""


def _container(reference):
    """The elements after the title, separated with commas: Journal, vol. 3, no. 2, 2008"""
    fields = reference.fields
    kind = KINDS[reference.entry_type]
    if kind == "article":
        return [italic(fields["journal"]),
                f"vol. {fields['volume']}" if fields.get("volume") else "",
                f"no. {fields['number']}" if fields.get("number") else "",
                fields.get("year"), _pages(fields)]
    if kind == "part":
        return [italic(fields["booktitle"]),
                _edited_by(fields["editor"]) if fields.get("editor") else "",
                publisher_of(fields), fields.get("year"), _pages(fields)]
    if kind == "thesis":
        degree = thesis_kind(reference.entry_type, "Master’s thesis", "PhD dissertation")
        return [fields.get("school"), degree]
    if kind == "unpublished":
        return ["Unpublished manuscript", fields.get("year")]
    number = ""
    if reference.entry_type == "techreport":
        number = f"Technical Report {fields['number']}" if fields.get("number") \
            else "Technical Report"
    return [f"{fields['edition']} ed." if fields.get("edition") else "",
            f"vol. {fields['volume']}" if reference.entry_type == "proceedings"
            and fields.get("volume") else "",
            number, fields.get("howpublished"), publisher_of(fields), fields.get("year"),
            f"ch. {fields['chapter']}" if reference.entry_type == "inbook" else "",
            _pages(fields) if reference.entry_type == "inbook" else ""]


def to_mla(reference):
    """
    Martin, Robert C., and Martin Fowler. “Clean Code.” Journal of Software,
    vol. 3, no. 2, 2008, pp. 10–20. Articles, papers and manuscripts have
    their titles in quotes, other works in italics. A missing year is left out.
    """
    fields = reference.fields
    kind = KINDS[reference.entry_type]
    parts = []
    if fields.get("author"):
        parts.append(escape(end_sentence(join_authors(fields["author"]))))
    elif fields.get("editor"):
        many = len(parse_names(fields["editor"])) > 1
        parts.append(escape(f"{join_authors(fields['editor'])}, "
                            f"{'editors' if many else 'editor'}."))
    if fields.get("title"):
        if kind in ("article", "part", "unpublished"):
            parts.append(quoted(fields["title"], "."))
        else:
            parts.append(italic_sentence(fields["title"]))
    if kind == "thesis" and fields.get("year"):
        # a thesis: the year after the title and the school after it
        parts.append(escape(f"{fields['year']}."))
    elements = [part for part in _container(reference) if part]
    if elements and str(elements[0])[:1].islower():
        # the first element starts a sentence: vol. 2 -> Vol. 2
        elements[0] = elements[0][0].upper() + elements[0][1:]
    container = Markup(", ").join(escape(part) for part in elements)
    if container:
        parts.append(container + Markup("."))
    if fields.get("series"):
        parts.append(escape(end_sentence(fields["series"])))
    if fields.get("doi"):
        parts.append(escape(end_sentence(doi_address(fields["doi"]))))
    elif fields.get("url"):
        parts.append(escape(end_sentence(fields["url"])))
    if fields.get("note"):
        parts.append(escape(end_sentence(fields["note"])))
    return Markup(" ").join(parts)
