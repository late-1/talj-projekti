import re

import pytest
from markupsafe import Markup

from citation import STYLES, to_apa, to_chicago, to_citations, to_harvard, to_ieee, to_mla
from citation.names import Name, initials, parse_name, split_names
from entities.reference import Reference
from reference_types import ENTRY_TYPES


def reference(entry_type, **fields):
    return Reference(1, 1, entry_type, "key", fields)


ARTICLE = {
    "author": "Martin, Robert C. and Fowler, Martin", "title": "Clean Code",
    "journal": "Journal of Software", "year": "2008", "volume": "3", "number": "2",
    "pages": "10-20", "doi": "10.1000/182",
}

BOOK = {
    "author": "Fowler, Martin", "title": "Refactoring", "publisher": "Addison-Wesley",
    "address": "Boston", "edition": "2nd", "year": "1999",
}

INPROCEEDINGS = {
    "author": "Vihavainen, Arto and Paksula, Matti and Luukkainen, Matti",
    "title": "Extreme Apprenticeship", "booktitle": "SIGCSE '11", "publisher": "ACM",
    "pages": "93-98", "year": "2011",
}

INCOLLECTION = {
    "author": "Doe, Jane", "title": "A Part", "booktitle": "Collected Works",
    "editor": "Roe, Rick and Poe, Pia", "publisher": "Gaudeamus", "year": "2017", "pages": "1-2",
}

# every field a type can have, so that every part of every style is written
FULL = {
    "author": "Doe, Jane and Roe, Rick", "editor": "Poe, Pia", "title": "Title",
    "journal": "Journal", "booktitle": "Book", "publisher": "Publisher", "address": "Helsinki",
    "school": "University", "institution": "Institute", "organization": "Organization",
    "howpublished": "Online", "chapter": "3", "edition": "2nd", "series": "Series",
    "volume": "4", "number": "5", "pages": "6-7", "year": "2020", "note": "A note",
    "doi": "10.1/2", "url": "https://example.com",
}


# names

@pytest.mark.parametrize("text, expected", [
    ("Martin, Robert C.", Name("Robert C.", "", "Martin", "")),
    ("Robert C. Martin", Name("Robert C.", "", "Martin", "")),
    ("Ludwig van Beethoven", Name("Ludwig", "van", "Beethoven", "")),
    ("van Beethoven, Ludwig", Name("Ludwig", "van", "Beethoven", "")),
    ("de la Fontaine, Jean", Name("Jean", "de la", "Fontaine", "")),
    ("King, Jr., Martin Luther", Name("Martin Luther", "", "King", "Jr.")),
    ("{ACME Inc.}", Name("", "", "ACME Inc.", "")),
    ("Plato", Name("", "", "Plato", "")),
    ("M{\\\"a}kel{\\\"a}, Matti", Name("Matti", "", "M{\\\"a}kel{\\\"a}", "")),
    ("  Martin,\n Robert ", Name("Robert", "", "Martin", "")),
    # braces around each word, not the whole name: a person, not an organization
    ("{ACME} {Inc.}", Name("{ACME}", "", "{Inc.}", "")),
])
def test_parse_name(text, expected):
    assert parse_name(text) == expected


def test_and_in_braces_does_not_separate_names():
    assert split_names("{Barnes and Noble} and Martin, Robert") == [
        "{Barnes and Noble}", "Martin, Robert"]
    assert split_names("Anderson, Sandra") == ["Anderson, Sandra"]


@pytest.mark.parametrize("first, spaced, expected", [
    ("Robert", True, "R."),
    ("Robert Cecil", True, "R. C."),
    ("Robert Cecil", False, "R.C."),
    ("Robert C.", True, "R. C."),
    ("Jean-Paul", True, "J.-P."),
    ("{\\\"A}sa", True, "{\\\"A}."),
    # an extra hyphen is left out, and a brace that is not closed is kept
    ("Jean--Paul", True, "J.-P."),
    ("{Asa", True, "{Asa."),
    ("", True, ""),
])
def test_initials(first, spaced, expected):
    assert initials(first, spaced) == expected


# the styles for the three main types

@pytest.mark.parametrize("style, expected", [
    (to_apa, "Martin, R. C., &amp; Fowler, M. (2008). Clean Code. <i>Journal of Software</i>, "
             "<i>3</i>(2), 10–20. https://doi.org/10.1000/182"),
    (to_chicago, "Martin, Robert C., and Martin Fowler. “Clean Code.” <i>Journal of Software</i> "
                 "3, no. 2 (2008): 10–20. https://doi.org/10.1000/182."),
    (to_harvard, "Martin, R.C. and Fowler, M. (2008) ‘Clean Code’, <i>Journal of Software</i>, "
                 "3(2), pp. 10–20. Available at: https://doi.org/10.1000/182"),
    (to_ieee, "R. C. Martin and M. Fowler, “Clean Code,” <i>Journal of Software</i>, vol. 3, "
              "no. 2, pp. 10–20, 2008, doi: 10.1000/182."),
    (to_mla, "Martin, Robert C., and Martin Fowler. “Clean Code.” <i>Journal of Software</i>, "
             "vol. 3, no. 2, 2008, pp. 10–20. https://doi.org/10.1000/182."),
])
def test_article_in_each_style(style, expected):
    assert style(reference("article", **ARTICLE)) == expected


@pytest.mark.parametrize("style, expected", [
    (to_apa, "Fowler, M. (1999). <i>Refactoring</i> (2nd ed.). Boston: Addison-Wesley."),
    (to_chicago, "Fowler, Martin. <i>Refactoring</i>. 2nd ed. Boston: Addison-Wesley, 1999."),
    (to_harvard, "Fowler, M. (1999) <i>Refactoring</i>. 2nd edn. Boston: Addison-Wesley."),
    (to_ieee, "M. Fowler, <i>Refactoring</i>, 2nd ed. Boston: Addison-Wesley, 1999."),
    (to_mla, "Fowler, Martin. <i>Refactoring</i>. 2nd ed., Addison-Wesley, 1999."),
])
def test_book_in_each_style(style, expected):
    assert style(reference("book", **BOOK)) == expected


@pytest.mark.parametrize("style, expected", [
    (to_apa, "Vihavainen, A., Paksula, M., &amp; Luukkainen, M. (2011). Extreme Apprenticeship. "
             "In <i>SIGCSE &#39;11</i> (pp. 93–98). ACM."),
    (to_chicago, "Vihavainen, Arto, Matti Paksula, and Matti Luukkainen. “Extreme "
                 "Apprenticeship.” In <i>SIGCSE &#39;11</i>, 93–98. ACM, 2011."),
    (to_harvard, "Vihavainen, A., Paksula, M. and Luukkainen, M. (2011) ‘Extreme "
                 "Apprenticeship’, in <i>SIGCSE &#39;11</i>. ACM, pp. 93–98."),
    (to_ieee, "A. Vihavainen, M. Paksula, and M. Luukkainen, “Extreme Apprenticeship,” in "
              "<i>SIGCSE &#39;11</i>, ACM, 2011, pp. 93–98."),
    (to_mla, "Vihavainen, Arto, et al. “Extreme Apprenticeship.” <i>SIGCSE &#39;11</i>, ACM, "
             "2011, pp. 93–98."),
])
def test_inproceedings_in_each_style(style, expected):
    assert style(reference("inproceedings", **INPROCEEDINGS)) == expected


@pytest.mark.parametrize("style, expected", [
    (to_apa, "In R. Roe &amp; P. Poe (Eds.), <i>Collected Works</i> (pp. 1–2)."),
    (to_chicago, "In <i>Collected Works</i>, edited by Rick Roe and Pia Poe, 1–2."),
    (to_harvard, "in Roe, R. and Poe, P. (eds) <i>Collected Works</i>. Gaudeamus, pp. 1–2."),
    (to_ieee, "in <i>Collected Works</i>, R. Roe and P. Poe, Eds., Gaudeamus, 2017, pp. 1–2."),
    (to_mla, "<i>Collected Works</i>, edited by Rick Roe and Pia Poe, Gaudeamus, 2017, "
             "pp. 1–2."),
])
def test_editors_of_a_collection_in_each_style(style, expected):
    assert expected in style(reference("incollection", **INCOLLECTION))


def test_mla_shows_the_first_of_more_than_two_editors_and_et_al():
    collection = {**INCOLLECTION, "editor": "Roe, Rick and Poe, Pia and Lee, Lou"}
    assert "<i>Collected Works</i>, edited by Rick Roe et al., Gaudeamus" \
        in to_mla(reference("incollection", **collection))


def test_harvard_article_with_a_number_but_no_volume():
    article = {**ARTICLE, "volume": "", "pages": "", "doi": ""}
    assert to_harvard(reference("article", **article)) == (
        "Martin, R.C. and Fowler, M. (2008) ‘Clean Code’, <i>Journal of Software</i>, no. 2.")


@pytest.mark.parametrize("author, expected", [
    ("Martin, Robert", "R. Martin, <i>Journal of Software</i>, 2008."),
    ("", "<i>Journal of Software</i>, 2008."),
])
def test_ieee_article_without_a_title(author, expected):
    """Without a title the authors are followed by the source"""
    assert to_ieee(reference("article", author=author, journal="Journal of Software",
                             year="2008")) == expected


# authors, editors, years and titles

def names(count):
    return " and ".join(f"Last{number}, First{number}" for number in range(1, count + 1))


@pytest.mark.parametrize("style, count, expected", [
    # APA: up to 20, then the first 19, an ellipsis and the last
    (to_apa, 20, "Last19, F., &amp; Last20, F. (2000)."),
    (to_apa, 21, "Last19, F., . . . Last21, F. (2000)."),
    # Chicago: up to 10, then the first seven and et al.
    (to_chicago, 10, "First9 Last9, and First10 Last10."),
    (to_chicago, 11, "First6 Last6, First7 Last7, et al."),
    # Harvard: up to 3, then the first and et al.
    (to_harvard, 3, "Last1, F., Last2, F. and Last3, F. (2000)"),
    (to_harvard, 4, "Last1, F. et al. (2000)"),
    # IEEE: up to 6, then the first and et al.
    (to_ieee, 6, "F. Last5, and F. Last6, “Title,”"),
    (to_ieee, 7, "F. Last1 et al., “Title,”"),
    # MLA: up to 2, then the first and et al.
    (to_mla, 2, "Last1, First1, and First2 Last2."),
    (to_mla, 3, "Last1, First1, et al."),
])
def test_number_of_authors_shown(style, count, expected):
    text = style(reference("article", author=names(count), title="Title", journal="J",
                           year="2000"))
    assert expected in text
    # the authors left out are not shown: APA leaves out the last but one,
    # the others the last one
    if ". . ." in expected:
        assert not re.search(rf"Last{count - 1}\b", text)
    elif "et al." in expected:
        assert not re.search(rf"Last{count}\b", text)


@pytest.mark.parametrize("style, one, many", [
    (to_apa, "Roe, R. (Ed.) (2014).", "Roe, R., &amp; Poe, P. (Eds.) (2014)."),
    (to_chicago, "Roe, Rick, ed.", "Roe, Rick, and Pia Poe, eds."),
    (to_harvard, "Roe, R. (ed.) (2014)", "Roe, R. and Poe, P. (eds) (2014)"),
    (to_ieee, "R. Roe, Ed.,", "R. Roe and P. Poe, Eds.,"),
    (to_mla, "Roe, Rick, editor.", "Roe, Rick, and Pia Poe, editors."),
])
def test_editors_come_first_without_authors(style, one, many):
    for editor, expected in [("Roe, Rick", one), ("Roe, Rick and Poe, Pia", many)]:
        text = style(reference("proceedings", editor=editor, title="Proceedings", year="2014"))
        assert text.startswith(expected)


@pytest.mark.parametrize("style, expected", [
    (to_apa, "Martin, R. (n.d.)."),
    (to_chicago, "<i>Journal of Software</i> (n.d.)."),
    (to_harvard, "Martin, R. (no date)"),
    (to_ieee, "<i>Journal of Software</i>."),
    (to_mla, "<i>Journal of Software</i>."),
])
def test_missing_year(style, expected):
    text = style(reference("article", author="Martin, Robert", title="Clean Code",
                           journal="Journal of Software"))
    assert expected in text
    assert "None" not in text


@pytest.mark.parametrize("style", [to_apa, to_chicago, to_harvard, to_ieee, to_mla])
@pytest.mark.parametrize("entry_type", ["article", "book"])
def test_title_ending_with_question_mark_gets_no_other_mark(style, entry_type):
    fields = {**(ARTICLE if entry_type == "article" else BOOK), "title": "Why Code?"}
    text = str(style(reference(entry_type, **fields)))
    assert "Why Code?" in text
    assert not re.search(r"\?(</i>)?[”’]?\.", text), text


@pytest.mark.parametrize("style", [to_apa, to_chicago, to_harvard, to_ieee, to_mla])
def test_without_authors_the_title_comes_first(style):
    text = style(reference("book", title="Refactoring", publisher="Addison-Wesley",
                           year="1999"))
    assert text.startswith("<i>Refactoring</i>")


@pytest.mark.parametrize("style", [to_apa, to_chicago, to_harvard, to_ieee, to_mla])
def test_values_are_escaped(style):
    result = style(reference("article", author="<b>Martin</b>, Robert", title="<script>x",
                             journal="A & B", year="2008"))
    assert isinstance(result, Markup)
    assert "<b>" not in result and "<script>" not in result
    assert "&lt;b&gt;Martin&lt;/b&gt;" in result
    assert "<i>A &amp; B</i>" in result


# every type in every style

@pytest.mark.parametrize("style", [to_apa, to_chicago, to_harvard, to_ieee, to_mla])
@pytest.mark.parametrize("entry_type", list(ENTRY_TYPES))
def test_every_type_with_every_field_has_no_empty_parts(style, entry_type):
    # the reference keeps only the fields of its type
    text = str(style(reference(entry_type, **FULL)))
    assert "Title" in text
    # proceedings have editors but no authors
    assert ("Poe" if entry_type == "proceedings" else "Doe") in text
    # IEEE writes an unpublished work without a year
    assert "2020" in text or (style is to_ieee and entry_type == "unpublished")
    for wrong in ["()", ", ,", ",.", " ,", " .", "..", "  ", "None"]:
        assert wrong not in text.replace(". . .", ""), (wrong, text)


@pytest.mark.parametrize("style", [to_apa, to_chicago, to_harvard, to_ieee, to_mla])
@pytest.mark.parametrize("entry_type", list(ENTRY_TYPES))
def test_every_type_with_only_the_required_fields(style, entry_type):
    fields = {name: FULL[name] for name in ENTRY_TYPES[entry_type]["required"]}
    text = str(style(reference(entry_type, **fields)))
    # misc has no required fields
    assert "Title" in text or entry_type == "misc"
    for wrong in ["()", ", ,", ",.", " ,", " .", "..", "  ", "None"]:
        assert wrong not in text, (wrong, text)


def test_citations_are_in_alphabetical_order_with_their_names():
    citations = to_citations(reference("article", **ARTICLE))
    assert [(style_id, name) for style_id, name, _ in citations] == [
        ("apa", "APA"), ("chicago", "Chicago"), ("harvard", "Harvard"), ("ieee", "IEEE"),
        ("mla", "MLA")]
    assert [text for _, _, text in citations] == [
        style(reference("article", **ARTICLE)) for _, _, style in STYLES]
