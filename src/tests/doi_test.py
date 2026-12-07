import html
import re

import pytest
import requests

import doi_lookup
from repositories import reference_repository

PROCEEDINGS_DOI = "10.1145/2380552.2380613"
ARTICLE_DOI = "10.1145/361598.361623"
CHAPTER_DOI = "10.1007/978-3-540-24853-8_4"


@pytest.fixture
def logged_in(actions):
    actions.register("maija")


def autofill(actions, **fields):
    """Posts the add form with autofill; doi_query is the DOI or link"""
    data = {"entry_type": "article", "autofill": "yes", "csrf_token": actions.csrf_token()}
    data.update(fields)
    return html.unescape(actions.client.post("/add", data=data).get_data(as_text=True))


def value_of(page, name):
    match = re.search(rf'name="{name}" id="{name}" value="([^"]*)"', page)
    return match.group(1) if match else None


def checked_type(page):
    return re.search(r'name="entry_type" id="type-\w+" value="(\w+)" checked', page).group(1)


# what the user gives

@pytest.mark.parametrize("text", [
    "10.1145/2380552.2380613",
    "  10.1145/2380552.2380613  ",
    "doi:10.1145/2380552.2380613",
    "https://doi.org/10.1145/2380552.2380613",
    "http://dx.doi.org/10.1145/2380552.2380613",
    "https://dl.acm.org/doi/10.1145/2380552.2380613",
    "https://dl.acm.org/doi/10.1145/2380552.2380613?download=true#sec1",
    "https://doi.org/10.1145%2F2380552.2380613",
    "See 10.1145/2380552.2380613.",
])
def test_doi_is_found_in_what_the_user_gives(text):
    assert doi_lookup.parse_doi(text) == PROCEEDINGS_DOI


@pytest.mark.parametrize("text,message", [
    ("", "Give a DOI, for example 10.1145/2380552.2380613"),
    (None, "Give a DOI, for example 10.1145/2380552.2380613"),
    ("   ", "Give a DOI, for example 10.1145/2380552.2380613"),
    ("clean code", "Not a DOI: clean code"),
    ("10.1/2", "Not a DOI: 10.1/2"),
    ("https://dl.acm.org/", "Not a DOI: https://dl.acm.org/"),
])
def test_text_without_a_doi_is_an_error(text, message):
    with pytest.raises(doi_lookup.DoiError, match=f"^{re.escape(message)}$"):
        doi_lookup.parse_doi(text)


# turning the details into a reference

@pytest.mark.parametrize("csl_type,entry_type", [
    ("journal-article", "article"),
    ("article-journal", "article"),
    ("proceedings-article", "inproceedings"),
    ("paper-conference", "inproceedings"),
    ("book", "book"),
    ("monograph", "book"),
    ("edited-book", "book"),
    ("reference-book", "book"),
    ("book-chapter", "incollection"),
    ("chapter", "incollection"),
    ("report", "techreport"),
    ("dissertation", "phdthesis"),
    ("thesis", "phdthesis"),
    ("proceedings", "proceedings"),
    ("posted-content", "misc"),
    ("dataset", "misc"),
    ("article", "misc"),
    (None, "misc"),
])
def test_type_of_the_details_chooses_the_entry_type(csl_type, entry_type):
    assert doi_lookup.to_reference({"type": csl_type}, "10.1234/x")[0] == entry_type


def test_journal_article_fills_the_article_fields():
    csl = {
        "type": "journal-article", "title": "On the criteria",
        "author": [{"given": "D. L.", "family": "Parnas"}],
        "container-title": "Communications of the ACM", "volume": "15", "issue": "12",
        "page": "1053-1058", "issued": {"date-parts": [[1972, 12]]},
        "publisher": "ACM", "ISBN": ["123"],
    }
    assert doi_lookup.to_reference(csl, ARTICLE_DOI) == ("article", {
        "author": "Parnas, D. L.", "title": "On the criteria",
        "journal": "Communications of the ACM", "year": "1972", "volume": "15",
        "number": "12", "pages": "1053-1058", "doi": ARTICLE_DOI,
    })


def test_proceedings_article_has_the_book_title_and_the_publisher():
    csl = {"type": "proceedings-article", "title": "T", "container-title": ["Proc. X"],
           "publisher": "ACM", "author": [{"given": "A", "family": "B"}],
           "issued": {"date-parts": [[2012]]}}
    assert doi_lookup.to_reference(csl, PROCEEDINGS_DOI)[1] == {
        "author": "B, A", "title": "T", "booktitle": "Proc. X", "publisher": "ACM",
        "year": "2012", "doi": PROCEEDINGS_DOI,
    }


def test_proceedings_article_without_a_container_has_the_event_as_the_book_title():
    csl = {"type": "paper-conference", "event": "SIGITE '12"}
    assert doi_lookup.to_reference(csl, "10.1234/x")[1]["booktitle"] == "SIGITE '12"


def test_book_has_the_publisher_address_and_isbn():
    csl = {"type": "book", "title": "Pro Git", "publisher": "Apress",
           "publisher-location": "Berkeley, CA", "ISBN": ["9781484200773", "9781484200766"],
           "edition": "2", "issued": {"date-parts": [[2014]]}}
    assert doi_lookup.to_reference(csl, "10.1007/x")[1] == {
        "title": "Pro Git", "publisher": "Apress", "year": "2014", "address": "Berkeley, CA",
        "edition": "2", "isbn": "9781484200773",
    }


def test_chapter_has_the_book_title_and_the_editors():
    csl = {"type": "book-chapter", "title": "Ch", "container-title": "The Book",
           "editor": [{"given": "Rita", "family": "Roe"}], "page": "29-37",
           "publisher": "Springer"}
    assert doi_lookup.to_reference(csl, CHAPTER_DOI)[1] == {
        "editor": "Roe, Rita", "title": "Ch", "booktitle": "The Book", "publisher": "Springer",
        "pages": "29-37",
    }


def test_report_has_the_publisher_as_the_institution():
    csl = {"type": "report", "publisher": "University of Helsinki", "number": "C-2020-1"}
    assert doi_lookup.to_reference(csl, "10.1234/x")[1] == {
        "institution": "University of Helsinki", "number": "C-2020-1",
    }


def test_dissertation_has_the_publisher_as_the_school():
    csl = {"type": "dissertation", "publisher": "Aalto University"}
    assert doi_lookup.to_reference(csl, "10.1234/x")[1]["school"] == "Aalto University"


def test_misc_has_the_doi_address_and_the_publisher():
    csl = {"type": "posted-content", "title": "Attention", "publisher": "arXiv"}
    assert doi_lookup.to_reference(csl, "10.48550/arXiv.1706.03762")[1] == {
        "title": "Attention", "howpublished": "arXiv",
        "url": "https://doi.org/10.48550/arXiv.1706.03762",
    }


def test_fields_that_the_type_does_not_have_are_left_out():
    csl = {"type": "journal-article", "publisher": "ACM", "ISBN": "1", "edition": "2",
           "publisher-location": "New York"}
    assert doi_lookup.to_reference(csl, "10.1234/x")[1] == {"doi": "10.1234/x"}


@pytest.mark.parametrize("csl_type,has_doi", [
    ("journal-article", True), ("proceedings-article", True), ("book", False),
    ("book-chapter", False), ("report", False), ("posted-content", False),
])
def test_doi_is_filled_in_only_when_the_type_has_the_doi_field(csl_type, has_doi):
    fields = doi_lookup.to_reference({"type": csl_type}, "10.1234/x")[1]
    assert ("doi" in fields) is has_doi


@pytest.mark.parametrize("person,name", [
    ({"given": "Robert C.", "family": "Martin"}, "Martin, Robert C."),
    ({"given": "Ludwig", "family": "Beethoven", "non-dropping-particle": "van"},
     "van Beethoven, Ludwig"),
    ({"given": "Martin Luther", "family": "King", "suffix": "Jr."}, "King, Jr., Martin Luther"),
    ({"family": "Plato"}, "Plato"),
    ({"family": "World Health Organization"}, "{World Health Organization}"),
    ({"literal": "The Open Group"}, "{The Open Group}"),
    ({"name": "ACM"}, "{ACM}"),
    ({}, ""),
])
def test_names_are_written_like_in_bibtex(person, name):
    assert doi_lookup.to_reference({"type": "journal-article", "author": [person]},
                            "10.1234/x")[1].get("author", "") == name


def test_several_authors_are_joined_with_and():
    csl = {"type": "journal-article", "author": [
        {"given": "Matti", "family": "Luukkainen"}, {"given": "Arto", "family": "Vihavainen"},
        {"literal": "The Team"}]}
    assert doi_lookup.to_reference(csl, "10.1234/x")[1]["author"] == \
        "Luukkainen, Matti and Vihavainen, Arto and {The Team}"


@pytest.mark.parametrize("csl,title", [
    ({"title": "Clean Code"}, "Clean Code"),
    ({"title": ["Clean Code", "Other"]}, "Clean Code"),
    ({"title": "Clean Code", "subtitle": ["A Handbook"]}, "Clean Code: A Handbook"),
    ({"title": "Clean Code: A Handbook", "subtitle": ["A Handbook"]}, "Clean Code: A Handbook"),
    ({"title": "The <i>E. coli</i> genome &amp; more"}, "The E. coli genome & more"),
    ({"title": "  Many\n  spaces  "}, "Many spaces"),
])
def test_title_is_plain_text_with_the_subtitle(csl, title):
    csl["type"] = "journal-article"
    assert doi_lookup.to_reference(csl, "10.1234/x")[1]["title"] == title


@pytest.mark.parametrize("csl,year", [
    ({"issued": {"date-parts": [[2012, 10, 11]]}}, "2012"),
    ({"issued": {"date-parts": [[None]]}, "published-print": {"date-parts": [[2013]]}},
     "2013"),
    ({"published-online": {"date-parts": [[2014, 1]]}}, "2014"),
    ({"created": {"date-parts": [[2015]]}}, "2015"),
    ({}, None),
])
def test_year_is_the_year_of_publishing(csl, year):
    csl["type"] = "journal-article"
    assert doi_lookup.to_reference(csl, "10.1234/x")[1].get("year") == year


# fetching from doi.org

class FakeResponse:
    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self.data = data

    def json(self):
        if self.data is None:
            raise ValueError("not JSON")
        return self.data


def test_details_are_asked_from_doi_org_in_csl_json(monkeypatch):
    calls = []

    def fake_get(url, headers, timeout):
        calls.append((url, headers, timeout))
        return FakeResponse(200, {"type": "book"})

    monkeypatch.setattr(requests, "get", fake_get)
    assert doi_lookup.fetch_from_doi_org("10.1007/978-1-4842-0076-6") == {"type": "book"}
    assert calls == [("https://doi.org/10.1007/978-1-4842-0076-6",
                      {"Accept": "application/vnd.citationstyles.csl+json"}, 10)]


@pytest.mark.parametrize("response,message", [
    (FakeResponse(404), "No reference found with the DOI 10.1234/x"),
    (FakeResponse(500), "Could not fetch the details. Try again later or fill them in."),
    (FakeResponse(200), "No details found for the DOI 10.1234/x"),
])
def test_doi_org_errors_are_told_to_the_user(monkeypatch, response, message):
    monkeypatch.setattr(requests, "get", lambda url, headers, timeout: response)
    with pytest.raises(doi_lookup.DoiError, match=f"^{re.escape(message)}$"):
        doi_lookup.fetch_from_doi_org("10.1234/x")


@pytest.mark.parametrize("error", [requests.Timeout, requests.ConnectionError])
def test_unreachable_doi_org_is_told_to_the_user(monkeypatch, error):
    def fake_get(url, headers, timeout):
        raise error()

    monkeypatch.setattr(requests, "get", fake_get)
    with pytest.raises(doi_lookup.DoiError, match="^Could not fetch the details"):
        doi_lookup.fetch_from_doi_org("10.1234/x")


def test_tests_read_the_details_from_files():
    assert doi_lookup.lookup("https://doi.org/10.1145/361598.361623")[0] == "article"
    with pytest.raises(doi_lookup.DoiError, match="^No reference found with the DOI 10.1234/none$"):
        doi_lookup.lookup("10.1234/none")


def test_details_that_are_not_an_object_are_an_error(monkeypatch):
    monkeypatch.setattr(doi_lookup, "fetch", lambda found: ["not", "details"])
    with pytest.raises(doi_lookup.DoiError, match="^No details found for the DOI 10.1234/x$"):
        doi_lookup.lookup("10.1234/x")


# the add page

def test_doi_or_link_field_and_autofill_are_on_top_of_the_add_form(client, logged_in):
    page = client.get("/add").get_data(as_text=True)
    assert '<label for="doi_query">DOI or link</label>' in page
    assert 'maxlength="1000"' in page[page.index('id="doi_query"'):]
    form = page.index('id="reference-form"')
    assert form < page.index('id="doi_query"') < page.index('id="autofill"') \
        < page.index('name="entry_type"')
    assert re.search(r'<button type="submit" class="button" name="autofill" value="yes" '
                     r'id="autofill" formnovalidate>autofill</button>', page)
    assert "For example 10.1145/2380552.2380613 or a doi.org or ACM link." in page


def test_first_submit_button_of_the_add_form_adds_the_reference(client, logged_in):
    page = client.get("/add").get_data(as_text=True)
    first = re.search(r'<(button|input) type="submit"[^>]*>', page[page.index("<form"):])
    assert 'name="autofill"' not in first.group()


def test_doi_field_is_among_the_fields_of_the_add_form(client, logged_in):
    page = client.get("/add").get_data(as_text=True)
    assert page.count('name="doi"') == 1
    assert page.index('id="pages"') < page.index('id="doi"') < page.index('id="cite_key"')
    assert '<label for="doi">DOI<span class="optional-mark" > (optional)</span></label>' in page


def test_edit_form_keeps_the_doi_among_the_fields(client, actions, logged_in):
    actions.add_reference(doi="10.1234/x")
    reference = reference_repository.get_references(actions.session()["user_id"])[0]
    page = client.get(f"/references/{reference.id}/edit").get_data(as_text=True)
    assert 'id="autofill"' not in page
    assert 'id="doi_query"' not in page
    assert 'name="doi" id="doi" value="10.1234/x"' in page


def test_autofill_fills_in_the_type_and_the_fields(actions, logged_in):
    link = "https://dl.acm.org/doi/10.1145/2380552.2380613"
    page = autofill(actions, doi_query=link)
    assert "Details filled in from the DOI. Check them before adding." in page
    assert checked_type(page) == "inproceedings"
    # the link stays in its field, and the DOI field gets the DOI alone
    assert value_of(page, "doi_query") == link
    assert value_of(page, "doi") == PROCEEDINGS_DOI
    assert value_of(page, "author") == "Luukkainen, Matti and Vihavainen, Arto and Vikberg, Thomas"
    assert value_of(page, "title") == \
        "Three years of design-based research to reform a software engineering curriculum"
    assert value_of(page, "booktitle") == \
        "Proceedings of the 13th annual conference on Information technology education"
    assert value_of(page, "publisher") == "ACM"
    assert value_of(page, "year") == "2012"
    assert value_of(page, "pages") == "209-214"


def test_autofill_shows_a_more_type_in_the_more_menu(actions, logged_in):
    page = autofill(actions, doi_query=CHAPTER_DOI)
    assert checked_type(page) == "incollection"
    assert '<span class="type-more-label">incollection</span>' in page


def test_autofill_replaces_the_fields_and_keeps_the_key_tags_and_notes(actions, logged_in):
    page = autofill(actions, doi_query=ARTICLE_DOI, title="Old title", volume="99",
                    cite_key="parnas", tags="modules, classics", notes="Read it")
    assert value_of(page, "title") == \
        "On the criteria to be used in decomposing systems into modules"
    assert value_of(page, "volume") == "15"
    assert value_of(page, "cite_key") == "parnas"
    assert value_of(page, "tags") == "modules, classics"
    assert ">Read it</textarea>" in page


def test_autofill_empties_the_fields_the_details_do_not_have(actions, logged_in):
    page = autofill(actions, doi_query=ARTICLE_DOI, entry_type="book", isbn="123", edition="2")
    assert value_of(page, "isbn") == ""
    assert value_of(page, "edition") == ""


def test_autofill_replaces_the_doi_and_empties_it_for_a_type_without_it(actions, logged_in):
    page = autofill(actions, doi_query=ARTICLE_DOI, doi="10.9999/old")
    assert value_of(page, "doi") == ARTICLE_DOI
    page = autofill(actions, doi_query="10.1007/978-1-4842-0076-6", doi="10.9999/old")
    assert checked_type(page) == "book"
    assert value_of(page, "doi") == ""


@pytest.mark.parametrize("given,message", [
    ("", "Give a DOI, for example 10.1145/2380552.2380613"),
    ("clean code", "Not a DOI: clean code"),
    ("10.1234/none", "No reference found with the DOI 10.1234/none"),
    ("10.0000/unreachable", "Could not fetch the details. Try again later or fill them in."),
])
def test_autofill_error_keeps_the_form_as_it_was(actions, logged_in, given, message):
    page = autofill(actions, doi_query=given, entry_type="book", title="Refactoring",
                    tags="classics")
    assert message in page
    assert "Details filled in" not in page
    assert checked_type(page) == "book"
    assert value_of(page, "doi_query") == given
    assert value_of(page, "title") == "Refactoring"
    assert value_of(page, "tags") == "classics"


def test_autofill_error_with_an_unknown_type_shows_the_default_type(actions, logged_in):
    page = autofill(actions, doi_query="clean code", entry_type="nonsense")
    assert "Not a DOI: clean code" in page
    assert checked_type(page) == "article"


def test_autofill_adds_nothing(actions, logged_in):
    autofill(actions, doi_query=ARTICLE_DOI)
    assert reference_repository.get_references(actions.session()["user_id"]) == []


def test_autofill_needs_the_csrf_token(actions, logged_in):
    response = actions.client.post("/add", data={"autofill": "yes", "doi_query": ARTICLE_DOI,
                                                 "csrf_token": "wrong"})
    assert response.status_code == 403


def test_autofill_needs_logging_in(client):
    response = client.post("/add", data={"autofill": "yes", "doi_query": ARTICLE_DOI})
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_doi_or_link_is_not_saved_with_the_reference(actions, logged_in):
    actions.add_reference(doi_query="https://doi.org/10.1234/x")
    reference = reference_repository.get_references(actions.session()["user_id"])[0]
    assert "doi" not in reference.fields
    assert "doi.org" not in str(reference.fields)
