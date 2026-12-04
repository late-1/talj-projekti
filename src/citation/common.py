"""What the citation styles share: punctuation, pages, DOI, italics and kinds of works"""
import re

from markupsafe import Markup, escape

PAGE_RANGE = re.compile(r"(?<=\d)\s*-+\s*(?=\d)")
DOI_ADDRESS = re.compile(r"^https?://(dx\.)?doi\.org/", re.IGNORECASE)

# the entry types grouped by how the styles write them
KINDS = {
    "article": "article",
    "book": "book",
    "booklet": "book",
    "manual": "book",
    "misc": "book",
    "proceedings": "book",
    "inbook": "chapter",
    "incollection": "part",
    "inproceedings": "part",
    "conference": "part",
    "mastersthesis": "thesis",
    "phdthesis": "thesis",
    "techreport": "report",
    "unpublished": "unpublished",
}


def end_sentence(text):
    """Adds a full stop, unless the text already ends with a punctuation mark"""
    text = text.rstrip()
    return text if str(text).endswith((".", "?", "!")) else text + "."


def ends_with_mark(text):
    """True when a title ends with ? or !, after which no other mark is added"""
    return str(text).rstrip().endswith(("?", "!"))


def page_range(pages):
    return PAGE_RANGE.sub("–", pages)


def doi_address(doi):
    return doi if doi.startswith(("http://", "https://")) else f"https://doi.org/{doi}"


def bare_doi(doi):
    """https://doi.org/10.1/2 -> 10.1/2"""
    return DOI_ADDRESS.sub("", doi)


def italic(text):
    return Markup("<i>{}</i>").format(text)


def italic_sentence(title):
    """<i>Title</i>. with no full stop after a title ending with ? or !"""
    title = title.rstrip()
    return italic(title) + ("" if ends_with_mark(title) else ".")


def quoted(title, mark=""):
    """“Title,” with the mark inside the quotes; none after a title ending with ? or !"""
    title = title.rstrip()
    return escape(f"“{title}{'' if ends_with_mark(title) else mark}”")


def single_quoted(title):
    """‘Title’ (Harvard)"""
    return escape(f"‘{title.rstrip()}’")


def join(parts, separator=" "):
    """The parts that are not empty joined; the values are escaped"""
    return Markup(separator).join(escape(part) for part in parts if part)


def publisher_of(fields):
    """The publisher, or the organization or institution that published the work"""
    return fields.get("publisher") or fields.get("organization") or fields.get("institution") \
        or ""


def place_and_publisher(fields, publisher=None):
    """'Address: Publisher', 'Publisher' or 'Address'"""
    publisher = publisher_of(fields) if publisher is None else publisher
    return ": ".join(part for part in (fields.get("address"), publisher) if part)


def thesis_kind(entry_type, masters, doctoral):
    return masters if entry_type == "mastersthesis" else doctoral
