"""
The details of a reference fetched with its DOI. doi.org answers for every
DOI registry (Crossref, DataCite and others) in the CSL JSON format, which is
turned here into a BibTeX entry type and its fields.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote, unquote

import requests

from config import test_env
from reference_types import fields_of
from util import UserInputError

DOI_URL = "https://doi.org/"
CSL_JSON = "application/vnd.citationstyles.csl+json"
TIMEOUT_SECONDS = 10

# a DOI is 10.<registrant>/<anything>; also inside a doi.org or ACM link
DOI_PATTERN = re.compile(r"10\.\d{4,9}/\S+")

# the tests read the answers from files instead of doi.org
FIXTURES = Path(__file__).parent / "tests" / "doi_fixtures"

# CSL types and the entry types they become; the others become misc
ENTRY_TYPES = {
    "article-journal": "article",
    "journal-article": "article",
    "paper-conference": "inproceedings",
    "proceedings-article": "inproceedings",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "reference-book": "book",
    "book-chapter": "incollection",
    "chapter": "incollection",
    "report": "techreport",
    "thesis": "phdthesis",
    "dissertation": "phdthesis",
    "proceedings": "proceedings",
}


class DoiError(UserInputError):
    pass


def parse_doi(text):
    """
    The DOI in what the user gave: a DOI as such, doi:10.1/2 or a link
    such as https://doi.org/10.1/2 or https://dl.acm.org/doi/10.1/2
    """
    text = unquote((text or "").strip())
    match = DOI_PATTERN.search(text)
    if not match:
        if not text:
            raise DoiError("Give a DOI, for example 10.1145/2380552.2380613")
        raise DoiError(f"Not a DOI: {text}")
    # a link may go on with a query or a fragment, and a pasted DOI may end
    # with the punctuation of the sentence it was in
    return re.split(r"[?#]", match.group())[0].rstrip(".,;")


def fetch_from_doi_org(doi):
    try:
        response = requests.get(DOI_URL + quote(doi, safe="/"), headers={"Accept": CSL_JSON},
                                timeout=TIMEOUT_SECONDS)
    except requests.RequestException as error:
        raise DoiError("Could not fetch the details. Try again later or fill them in.") \
            from error
    if response.status_code == 404:
        raise DoiError(f"No reference found with the DOI {doi}")
    if response.status_code != 200:
        raise DoiError("Could not fetch the details. Try again later or fill them in.")
    try:
        return response.json()
    except ValueError as error:
        # the registry of the DOI does not give the details in CSL JSON
        raise DoiError(f"No details found for the DOI {doi}") from error


def fetch_fixture(doi):
    path = FIXTURES / (doi.lower().replace("/", "_") + ".json")
    if not path.is_file():
        raise DoiError(f"No reference found with the DOI {doi}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("error") == "unreachable":
        raise DoiError("Could not fetch the details. Try again later or fill them in.")
    return data


def fetch(doi):
    """The details of the DOI as CSL JSON"""
    return fetch_fixture(doi) if test_env else fetch_from_doi_org(doi)


def _text(value):
    """Plain text of a CSL value: the first one of a list, without HTML tags"""
    if isinstance(value, list):
        value = value[0] if value else ""
    if value is None:
        return ""
    value = html.unescape(re.sub(r"<[^>]+>", "", str(value)))
    return " ".join(value.split())


def _name(person):
    """A person in the BibTeX form 'von Last, Jr, First'; an organization in braces"""
    literal = _text(person.get("literal") or person.get("name"))
    family = " ".join(filter(None, [_text(person.get("non-dropping-particle")),
                                    _text(person.get("family"))]))
    if not family:
        return f"{{{literal}}}" if literal else ""
    given = " ".join(filter(None, [_text(person.get("given")),
                                   _text(person.get("dropping-particle"))]))
    if not given:
        # a family name of several words alone is the name of an organization
        return f"{{{family}}}" if " " in family else family
    suffix = _text(person.get("suffix"))
    return ", ".join(filter(None, [family, suffix, given]))


def _names(people):
    return " and ".join(filter(None, (_name(person) for person in people or [])))


def _year(csl):
    for key in ["issued", "published-print", "published-online", "created"]:
        parts = (csl.get(key) or {}).get("date-parts") or [[]]
        if parts[0] and parts[0][0]:
            return str(parts[0][0])
    return ""


def _title(csl):
    title = _text(csl.get("title"))
    subtitle = _text(csl.get("subtitle"))
    if title and subtitle and subtitle.lower() not in title.lower():
        return f"{title}: {subtitle}"
    return title


def to_reference(csl, doi):
    """The entry type and the fields of the reference in CSL JSON"""
    entry_type = ENTRY_TYPES.get(csl.get("type"), "misc")
    container = _text(csl.get("container-title"))
    publisher = _text(csl.get("publisher"))
    values = {
        "author": _names(csl.get("author")),
        "editor": _names(csl.get("editor")),
        "title": _title(csl),
        "journal": container,
        "booktitle": container or _text(csl.get("event")),
        "school": publisher,
        "institution": publisher,
        "howpublished": publisher or container,
        "publisher": publisher,
        "year": _year(csl),
        "volume": _text(csl.get("volume")),
        "number": _text(csl.get("issue") or csl.get("number")),
        "pages": _text(csl.get("page")),
        "address": _text(csl.get("publisher-location")),
        "edition": _text(csl.get("edition")),
        "isbn": _text(csl.get("ISBN")),
        "doi": doi,
        "url": DOI_URL + doi,
    }
    used = fields_of(entry_type)
    return entry_type, {name: value for name, value in values.items() if name in used and value}


def lookup(text):
    """The entry type and the fields of the reference with the DOI the user gave"""
    doi = parse_doi(text)
    csl = fetch(doi)
    if not isinstance(csl, dict):
        raise DoiError(f"No details found for the DOI {doi}")
    return to_reference(csl, doi)
