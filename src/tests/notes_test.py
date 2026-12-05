import html
import re

import pytest

from repositories import reference_repository
from tests.conftest import ARTICLE
from util import NOTES_MAX_LENGTH, UserInputError, validate_notes

NOTES = "Read chapters 1-3.\nGood examples of <naming> & functions.\n\n  Indented line"


@pytest.fixture
def logged_in(actions):
    actions.register("maija")


def own_references(actions):
    return reference_repository.get_references(actions.session()["user_id"])


def text_of(response):
    return response.get_data(as_text=True)


def edit(client, actions, reference_id, **fields):
    data = dict(ARTICLE)
    data.update(fields)
    data["csrf_token"] = actions.csrf_token()
    return client.post(f"/references/{reference_id}/edit", data=data)


def notes_box(page):
    """The text in the notes box of the BibTeX page"""
    match = re.search(r'<textarea name="notes" id="notes-text"[^>]*>(.*?)</textarea>', page, re.S)
    return match.group(1)


def save_notes(actions, reference_id, notes, csrf_token=None, back=None):
    url = f"/references/{reference_id}/notes"
    if back:
        url += f"?back={back}"
    token = actions.csrf_token() if csrf_token is None else csrf_token
    return actions.client.post(url, data={"notes": notes, "csrf_token": token})


def textarea(page):
    return html.unescape(re.search(r'<textarea name="notes" id="notes"[^>]*>(.*?)</textarea>',
                                   page, re.S).group(1))


@pytest.fixture
def with_notes(client, actions, logged_in):
    actions.add_reference(notes=NOTES)
    return own_references(actions)[0]


# validation

@pytest.mark.parametrize("given,expected", [
    ("Line one\nLine two", "Line one\nLine two"),
    ("Line one\r\nLine two\rLine three", "Line one\nLine two\nLine three"),
    ("  \n Some notes \n\n", "Some notes"),
    ("  spaces   inside  stay ", "spaces   inside  stay"),
    ("", None),
    (" \r\n\t ", None),
    (None, None),
])
def test_validate_notes(given, expected):
    assert validate_notes(given) == expected


def test_notes_have_a_length_limit():
    assert validate_notes("x" * NOTES_MAX_LENGTH) == "x" * NOTES_MAX_LENGTH
    with pytest.raises(UserInputError, match=f"at most {NOTES_MAX_LENGTH}"):
        validate_notes("x" * (NOTES_MAX_LENGTH + 1))


# adding and editing

def test_add_form_has_the_notes_field_last(client, logged_in):
    page = text_of(client.get("/add"))
    assert '<label for="notes">notes (optional)</label>' in page
    assert re.search(r'<textarea name="notes" id="notes" rows="6"\s+maxlength="5000">', page)
    assert "Only for you, not included in BibTeX." in page
    add = page.index('type="submit" value="add reference"')
    assert page.index('id="cite_key"') < page.index('id="notes"') < add


@pytest.mark.parametrize("entry_type,fields", [
    ("article", {}),
    ("misc", {"author": "", "title": "", "journal": "", "year": ""}),
])
def test_notes_are_stored_with_any_type(client, actions, logged_in, entry_type, fields):
    actions.add_reference(entry_type=entry_type, notes=NOTES, **fields)
    assert own_references(actions)[0].notes == NOTES.strip()


def test_reference_without_notes_has_none(client, actions, logged_in):
    actions.add_reference(notes="   ")
    assert own_references(actions)[0].notes is None


def test_failed_add_keeps_the_notes(client, actions, logged_in):
    page = text_of(actions.add_reference(year="20x8", notes=NOTES))
    assert textarea(page) == NOTES
    assert "&lt;naming&gt; &amp;" in page
    assert not own_references(actions)


def test_too_long_notes_are_not_added(client, actions, logged_in):
    page = text_of(actions.add_reference(notes="x" * (NOTES_MAX_LENGTH + 1)))
    assert "Notes can be at most 5000 characters long" in page
    assert not own_references(actions)


def test_edit_form_has_the_current_notes(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}/edit"))
    assert textarea(page) == NOTES.strip()


def test_edit_changes_and_removes_the_notes(client, actions, with_notes):
    edit(client, actions, with_notes.id, notes="New notes")
    assert own_references(actions)[0].notes == "New notes"
    edit(client, actions, with_notes.id, notes="")
    assert own_references(actions)[0].notes is None


def test_only_notes_can_be_changed(client, actions, with_notes):
    response = edit(client, actions, with_notes.id, notes="Other")
    assert response.status_code == 302
    edited = own_references(actions)[0]
    assert edited.notes == "Other"
    assert edited.cite_key == with_notes.cite_key
    assert edited.fields == with_notes.fields


def test_notes_do_not_make_a_reference_different(client, actions, with_notes):
    # the same reference with other notes is still the same reference
    page = text_of(actions.add_reference(notes="Something else"))
    assert 'id="duplicate-dialog"' in page
    assert textarea(page) == "Something else"
    actions.add_reference(notes="Something else", confirm_duplicate="yes")
    assert [r.notes for r in own_references(actions)] == ["Something else", NOTES.strip()]


def test_notes_are_not_searched(client, actions, with_notes):
    user_id = actions.session()["user_id"]
    assert not reference_repository.get_references(user_id, "chapters")


# BibTeX page

def test_notes_are_shown_in_their_box(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}"))
    box = notes_box(page)
    assert html.unescape(box) == NOTES.strip()
    assert "&lt;naming&gt; &amp; functions" in box


def test_empty_notes_box_tells_there_are_none(client, actions, logged_in):
    actions.add_reference()
    reference = own_references(actions)[0]
    page = text_of(client.get(f"/references/{reference.id}"))
    assert notes_box(page) == ""
    assert 'placeholder="No notes.">' in page


def test_notes_are_not_in_bibtex_citation_or_details(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}"))
    notes_start = page.index('id="notes-box" hidden')
    assert "chapters" not in page[:notes_start]
    response = client.post("/references/bib", data={
        "reference_id": str(with_notes.id), "csrf_token": actions.csrf_token(),
    })
    assert "chapters" not in text_of(response)
    assert "notes" not in text_of(response)


def test_bibtex_page_has_three_buttons_below_the_details(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}"))
    for name, label, box in [("bibtex", "bibtex", "bibtex"), ("citation", "cite", "citation"),
                             ("notes", "notes", "notes-box")]:
        assert re.search(
            rf'<button type="button" class="box-toggle" id="show-{name}" data-box="{box}"\s+'
            rf'aria-expanded="false" aria-controls="{box}">{label}</button>', page)
    order = [page.index(f'id="{name}"') for name in
             ["details", "show-bibtex", "show-citation", "show-notes", "bibtex", "citation",
              "notes-box"]]
    assert order == sorted(order)


def test_boxes_are_closed_by_default_and_shown_without_javascript(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}"))
    assert '<pre class="bibtex toggled-box" id="bibtex" hidden>' in page
    assert '<div class="reference-box citation toggled-box" id="citation" hidden>' in page
    assert 'id="notes-box" hidden>' in page
    noscript = page[page.index("<noscript>"):page.index("</noscript>")]
    assert ".box-toggle { display: none; }" in noscript
    assert ".toggled-box[hidden] { display: block; }" in noscript
    assert ".notes-form[hidden] { display: contents; }" in noscript
    assert 'src="/static/reference_boxes.js"' in page


def test_box_script_is_served(client):
    response = client.get("/static/reference_boxes.js")
    assert response.status_code == 200
    assert "aria-expanded" in text_of(response)


# writing the notes in the notes box of the BibTeX page

def test_notes_box_is_a_form_with_save_and_undo(client, actions, with_notes):
    page = text_of(client.get(f"/references/{with_notes.id}"))
    form = page[page.index('<form action="/references/'):page.index("</form>",
                page.index('class="notes-form'))]
    assert (f'<form action="/references/{with_notes.id}/notes" method="post" '
            'class="notes-form toggled-box" id="notes-box" hidden>') in form
    assert 'maxlength="5000"' in form
    assert f'name="csrf_token" value="{actions.csrf_token()}"' in form
    # undo is a reset button: it brings back the saved text without saving
    assert '<button type="submit" class="text-button" id="save-notes">save</button>' in form
    assert '<button type="reset" class="text-button" id="undo-notes">undo</button>' in form
    assert form.index("<textarea") < form.index('id="save-notes"') < form.index('id="undo-notes"')


def test_save_stores_the_notes_and_opens_the_box_again(client, actions, with_notes):
    response = save_notes(actions, with_notes.id, "Line one\r\nLine two ")
    assert response.status_code == 302
    assert response.headers["Location"] == f"/references/{with_notes.id}#notes-box"
    assert own_references(actions)[0].notes == "Line one\nLine two"
    page = text_of(client.get(f"/references/{with_notes.id}"))
    assert "Notes saved" in page
    assert notes_box(page) == "Line one\nLine two"


def test_save_changes_only_the_notes(client, actions, with_notes):
    save_notes(actions, with_notes.id, "Other")
    saved = own_references(actions)[0]
    assert saved.notes == "Other"
    assert saved.fields == with_notes.fields
    assert saved.cite_key == with_notes.cite_key


def test_saving_an_empty_box_removes_the_notes(client, actions, with_notes):
    save_notes(actions, with_notes.id, "  \n ")
    assert own_references(actions)[0].notes is None


def test_save_keeps_the_way_back_to_the_list(client, actions, with_notes):
    response = save_notes(actions, with_notes.id, "x", back="/references?query=clean")
    assert response.headers["Location"] == (
        f"/references/{with_notes.id}?back=%2Freferences%3Fquery%3Dclean#notes-box"
    )
    page = text_of(client.get(f"/references/{with_notes.id}?back=/references?query=clean"))
    assert (f'action="/references/{with_notes.id}/notes?back=%2Freferences%3Fquery%3Dclean"'
            in page)


def test_too_long_notes_are_not_saved(client, actions, with_notes):
    response = save_notes(actions, with_notes.id, "x" * (NOTES_MAX_LENGTH + 1))
    assert response.status_code == 302
    assert own_references(actions)[0].notes == NOTES.strip()
    assert "Notes can be at most 5000 characters long" in text_of(
        client.get(f"/references/{with_notes.id}"))


def test_save_needs_the_csrf_token(client, actions, with_notes):
    assert save_notes(actions, with_notes.id, "x", csrf_token="wrong").status_code == 403
    assert own_references(actions)[0].notes == NOTES.strip()


def test_save_needs_a_login(client, actions, with_notes):
    token = actions.csrf_token()
    actions.logout()
    response = save_notes(actions, with_notes.id, "x", csrf_token=token)
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/login")


def test_notes_of_another_user_cannot_be_saved(client, actions, with_notes):
    actions.logout()
    actions.register("matti")
    assert save_notes(actions, with_notes.id, "x").status_code == 404
    assert save_notes(actions, 999, "x").status_code == 404
    actions.logout()
    actions.login("maija")
    assert own_references(actions)[0].notes == NOTES.strip()


def test_repository_updates_only_own_notes(client, actions, with_notes):
    user_id = actions.session()["user_id"]
    assert not reference_repository.update_notes(user_id + 1, with_notes.id, "x")
    assert reference_repository.update_notes(user_id, with_notes.id, "y")
    assert own_references(actions)[0].notes == "y"


def test_script_opens_the_box_of_the_address(client):
    script = text_of(client.get("/static/reference_boxes.js"))
    assert "window.location.hash" in script
