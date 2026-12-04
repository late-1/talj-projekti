"""IEEE: a reference for a numbered list of references (without the number)"""
from markupsafe import Markup, escape

from .common import (KINDS, bare_doi, end_sentence, ends_with_mark, italic, page_range,
                     place_and_publisher, quoted, thesis_kind)
from .names import join_list, natural_initials, parse_names

# more authors than this: the first one and et al.
MAX_AUTHORS = 6


def join_authors(text):
    """R. C. Martin and M. Fowler; three or more: A, B, and C"""
    names = [natural_initials(name) for name in parse_names(text)]
    if len(names) > MAX_AUTHORS:
        return names[0] + " et al."
    return join_list(names, " and ", ", and ")


def _editors(text):
    many = len(parse_names(text)) > 1
    return f"{join_authors(text)}, {'Eds.' if many else 'Ed.'}"


def _pages(fields):
    return f"pp. {page_range(fields['pages'])}" if fields.get("pages") else ""


def _list(parts):
    """The parts that are not empty, separated with commas"""
    return Markup(", ").join(escape(part) for part in parts if part)


def _publication(fields, extra=()):
    """'Address: Publisher, 2008' and what follows it, separated with commas"""
    return _list([place_and_publisher(fields), fields.get("year"), *extra])


def _doi(fields):
    return f"doi: {bare_doi(fields['doi'])}" if fields.get("doi") else ""


def _book(reference, head, title_last):
    """
    R. C. Martin, Title, 2nd ed. Address: Publisher, 2008. title_last tells
    that head ends with a title that ends with ? or !, after which no full
    stop is added.
    """
    fields = reference.fields
    text = head
    added = bool(fields.get("edition") or fields.get("series")
                 or (reference.entry_type == "proceedings" and fields.get("volume")))
    if fields.get("edition"):
        text += f", {fields['edition']} ed"
    if reference.entry_type == "proceedings" and fields.get("volume"):
        text += f", vol. {fields['volume']}"
    if fields.get("series"):
        text += ", " + fields["series"]
    details = []
    if reference.entry_type == "inbook":
        details += [f"ch. {fields['chapter']}", _pages(fields)]
    rest = _list([fields.get("howpublished"), place_and_publisher(fields), fields.get("year"),
                  *details, _doi(fields)])
    end = Markup("") if title_last and not added else Markup(".")
    if not rest:
        return text + end
    return text + end + Markup(" ") + rest + Markup(".")


def _titled(reference, head, title):
    """R. C. Martin, “Title,” and the source separated with commas"""
    fields = reference.fields
    kind = KINDS[reference.entry_type]
    if kind == "article":
        source = [italic(fields["journal"]),
                  f"vol. {fields['volume']}" if fields.get("volume") else "",
                  f"no. {fields['number']}" if fields.get("number") else "",
                  _pages(fields), fields.get("year"), _doi(fields)]
    elif kind == "part":
        book = Markup("in ") + italic(fields["booktitle"])
        if fields.get("editor"):
            book += Markup(", ") + escape(_editors(fields["editor"]))
        source = [book, place_and_publisher(fields), fields.get("year"), _pages(fields),
                  _doi(fields)]
    elif kind == "thesis":
        degree = thesis_kind(reference.entry_type, "M.S. thesis", "Ph.D. dissertation")
        source = [degree, fields.get("school"), fields.get("address"), fields.get("year"),
                  _doi(fields)]
    elif kind == "report":
        number = f"Tech. Rep. {fields['number']}" if fields.get("number") else "Tech. Rep."
        source = [fields.get("institution"), fields.get("address"), number,
                  fields.get("year"), _doi(fields)]
    else:
        source = ["unpublished"]
    source = Markup(", ").join(escape(part) for part in source if part)
    if title:
        lead = head + (Markup(", ") if head else Markup("")) + quoted(title, ",")
        separator = Markup(" ")
    else:
        lead, separator = head, Markup(", ") if head else Markup("")
    return end_sentence(lead + separator + source)


def to_ieee(reference):
    """
    R. C. Martin and M. Fowler, “Clean code,” Journal of Software, vol. 3,
    no. 2, pp. 10–20, 2008. Articles, papers, theses, reports and manuscripts
    have their titles in quotes, books in italics. A missing year is left out.
    """
    fields = reference.fields
    kind = KINDS[reference.entry_type]
    head = Markup("")
    if fields.get("author"):
        head = escape(join_authors(fields["author"]))
    elif fields.get("editor"):
        head = escape(_editors(fields["editor"]))
    title = fields.get("title", "").rstrip()

    if kind in ("article", "part", "thesis", "report", "unpublished"):
        text = _titled(reference, head, title)
    elif head or title:
        if title:
            head = head + (Markup(", ") if head else Markup("")) + italic(title)
        text = _book(reference, head, bool(title) and ends_with_mark(title))
    else:
        rest = _publication(fields, [fields.get("howpublished"), _doi(fields)])
        text = rest + Markup(".") if rest else Markup("")

    parts = [text] if text else []
    if fields.get("note"):
        parts.append(escape(end_sentence(fields["note"])))
    if fields.get("url"):
        parts.append(escape(f"[Online]. Available: {fields['url']}"))
    return Markup(" ").join(parts)
