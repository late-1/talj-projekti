import html
import re

import pytest
from sqlalchemy import text

from config import db
from repositories import reference_repository, tag_repository
from tests.conftest import ARTICLE, BOOK
from util import TAG_MAX_LENGTH, TAGS_MAX, UserInputError, validate_tag, validate_tags


@pytest.fixture
def logged_in(actions):
    actions.register("maija")


def user_id(actions):
    return actions.session()["user_id"]


def text_of(response):
    return response.get_data(as_text=True)


def references(actions):
    return tag_repository.add_tags_to(
        user_id(actions), reference_repository.get_references(user_id(actions))
    )


def tags_in_db():
    """All the tags in the database, of every user"""
    return sorted(row[0] for row in db.session.execute(text("SELECT name FROM tags")))


def add(actions, tags="", **fields):
    return actions.add_reference(tags=tags, **fields)


def edit(actions, reference_id, tags, **fields):
    data = dict(ARTICLE)
    data.update(fields)
    data.update({"tags": tags, "csrf_token": actions.csrf_token()})
    return actions.client.post(f"/references/{reference_id}/edit", data=data)


def add_tag(actions, reference_id, tag, csrf_token=None, back=None):
    url = f"/references/{reference_id}/tags" + (f"?back={back}" if back else "")
    token = actions.csrf_token() if csrf_token is None else csrf_token
    return actions.client.post(url, data={"tag": tag, "csrf_token": token})


def remove_tag(actions, reference_id, tag, csrf_token=None):
    token = actions.csrf_token() if csrf_token is None else csrf_token
    return actions.client.post(f"/references/{reference_id}/tags/remove",
                               data={"tag": tag, "csrf_token": token})


@pytest.fixture
def three(client, actions, logged_in):
    """Three references; testing is on all of them, design on two and java on one"""
    add(actions, "java, testing, design", title="First")
    add(actions, "design, testing", title="Second")
    add(actions, "testing", title="Third")
    return {reference.title: reference for reference in references(actions)}


# validation

@pytest.mark.parametrize("given,expected", [
    ("testing", "testing"),
    ("Clean Code", "clean code"),
    ("  Design   Patterns ", "design patterns"),
    ("ÄÖ-tagi", "äö-tagi"),
    ("c++", "c++"),
    ("x" * TAG_MAX_LENGTH, "x" * TAG_MAX_LENGTH),
])
def test_valid_tags_are_in_lower_case(given, expected):
    assert validate_tag(given) == expected


@pytest.mark.parametrize("given,message", [
    ("", "Tag cannot be empty"),
    ("   ", "Tag cannot be empty"),
    (None, "Tag cannot be empty"),
    ("+", '"+" cannot be used as a tag'),
    (" + ", '"+" cannot be used as a tag'),
    ("a,b", "Tag cannot contain a comma"),
    ("x" * (TAG_MAX_LENGTH + 1), f"at most {TAG_MAX_LENGTH} characters"),
])
def test_invalid_tags(given, message):
    with pytest.raises(UserInputError, match=re.escape(message)):
        validate_tag(given)


@pytest.mark.parametrize("given,expected", [
    ("testing, Design", ["testing", "design"]),
    ("testing,,  , design,", ["testing", "design"]),
    ("Testing, testing, TESTING", ["testing"]),
    ("", []),
    (None, []),
])
def test_tags_of_the_form(given, expected):
    assert validate_tags(given) == expected


def test_plus_is_not_accepted_among_the_tags():
    with pytest.raises(UserInputError, match="cannot be used as a tag"):
        validate_tags("testing, +")


def test_a_reference_has_a_limited_number_of_tags():
    names = [f"tag{number}" for number in range(TAGS_MAX)]
    assert validate_tags(", ".join(names)) == names
    with pytest.raises(UserInputError, match=f"at most {TAGS_MAX} tags"):
        validate_tags(", ".join(names + ["one more"]))


# adding and editing

def test_add_form_has_the_tags_field(client, logged_in):
    page = text_of(client.get("/add"))
    assert '<label for="tags">tags (optional)</label>' in page
    assert '<input type="text" name="tags" id="tags" value=""' in page
    assert "Separate the tags with commas." in page
    assert page.index('id="cite_key"') < page.index('id="tags"') < page.index('id="notes"')
    assert 'src="/static/tag_editor.js"' in page


def test_tags_are_added_with_the_reference(client, actions, logged_in):
    add(actions, "Testing, Clean Code, testing")
    assert references(actions)[0].tags == ["clean code", "testing"]


def test_reference_without_tags(client, actions, logged_in):
    add(actions)
    assert references(actions)[0].tags == []
    assert tags_in_db() == []


@pytest.mark.parametrize("tags,message", [
    ("testing, +", '"+" cannot be used as a tag'),
    ("x" * (TAG_MAX_LENGTH + 1), "Tag can be at most"),
])
def test_invalid_tags_are_not_added(client, actions, logged_in, tags, message):
    page = text_of(add(actions, tags))
    assert html.unescape(message) in html.unescape(page)
    assert not references(actions)
    assert tags_in_db() == []
    # the form keeps what the user wrote
    assert f'name="tags" id="tags" value="{html.escape(tags)}"' in page


def test_add_form_suggests_the_tags_of_the_user(client, actions, three):
    page = text_of(client.get("/add"))
    suggestions = re.findall(r'<option value="([^"]*)"></option>', page)
    assert suggestions == ["testing", "design", "java"]


def test_edit_form_has_the_tags_of_the_reference(client, actions, three):
    page = text_of(client.get(f"/references/{three['First'].id}/edit"))
    assert 'name="tags" id="tags" value="testing, design, java"' in page


def test_edit_replaces_the_tags(client, actions, three):
    edit(actions, three["First"].id, "java, Kotlin", title="First")
    assert {r.title: r.tags for r in references(actions)}["First"] == ["java", "kotlin"]


def test_edit_removes_the_tags_that_are_no_longer_used(client, actions, three):
    edit(actions, three["First"].id, "testing", title="First")
    # java was only on the first reference; design is still on the second
    assert tags_in_db() == ["design", "testing"]


def test_failed_edit_keeps_the_tags(client, actions, three):
    edit(actions, three["First"].id, "kotlin", title="First", year="20x8")
    assert {r.title: r.tags for r in references(actions)}["First"] == ["testing", "design", "java"]
    assert "kotlin" not in tags_in_db()


def test_tags_do_not_make_a_reference_different(client, actions, three):
    page = text_of(add(actions, "other", title="Third"))
    assert 'id="duplicate-dialog"' in page
    assert 'name="tags" id="tags" value="other"' in page


# the tags are the user's own and exist only while they are on a reference

def test_tags_are_ordered_by_how_many_references_have_them(client, actions, three):
    assert tag_repository.get_tags(user_id(actions)) == ["testing", "design", "java"]
    assert three["First"].tags == ["testing", "design", "java"]
    # tags used equally often are in the order of their names
    add(actions, "zebra, alpha", title="Fourth")
    assert tag_repository.get_tags(user_id(actions))[2:] == ["alpha", "java", "zebra"]


def test_deleting_a_reference_removes_its_unused_tags(client, actions, three):
    actions.client.post(f"/references/{three['First'].id}/delete",
                        data={"csrf_token": actions.csrf_token()})
    assert tags_in_db() == ["design", "testing"]


def test_deleting_selected_references_removes_their_unused_tags(client, actions, three):
    actions.client.post("/references/delete", data={
        "reference_id": [str(three["First"].id), str(three["Second"].id)],
        "csrf_token": actions.csrf_token(),
    })
    assert tags_in_db() == ["testing"]


def test_users_have_their_own_tags(client, actions, three):
    actions.logout()
    actions.register("matti")
    add(actions, "Testing")
    assert tag_repository.get_tags(user_id(actions)) == ["testing"]
    assert tags_in_db() == ["design", "java", "testing", "testing"]
    # removing matti's only reference does not touch maija's tags
    reference_repository.delete_reference(user_id(actions), references(actions)[0].id)
    assert tags_in_db() == ["design", "java", "testing"]


def test_tags_of_other_users_references_cannot_be_set(client, actions, three):
    actions.logout()
    actions.register("matti")
    assert not tag_repository.set_tags(user_id(actions), three["First"].id, ["mine"])
    assert not tag_repository.add_tag(user_id(actions), three["First"].id, "mine")
    assert not tag_repository.remove_tag(user_id(actions), three["First"].id, "java")
    assert "mine" not in tags_in_db()
    assert "java" in tags_in_db()


# the list

def test_list_shows_the_tags_of_each_reference(client, actions, three):
    page = text_of(client.get("/references"))
    first = page[page.index(">First<"):]
    first = first[:first.index("</div>", first.index('class="reference-tags"'))]
    links = re.findall(r'<a href="/references\?tag=([^"]*)" class="tag">([^<]*)</a>', first)
    assert links == [("testing", "testing"), ("design", "design"), ("java", "java")]
    assert '<span class="tags-more" hidden>...</span>' in page
    assert 'src="/static/tag_overflow.js"' in page


def test_list_has_no_plus_and_no_row_without_tags(client, actions, logged_in):
    add(actions)
    page = text_of(client.get("/references"))
    assert 'class="reference-tags"' not in page
    assert 'class="tags-more"' not in page
    assert "tag-add" not in page


def test_list_has_no_plus_with_tags(client, actions, three):
    assert "tag-add" not in text_of(client.get("/references"))


def test_clicking_a_tag_lists_the_references_with_it(client, actions, three):
    page = text_of(client.get("/references?tag=design"))
    assert re.findall(r'class="reference-title">([^<]*)<', page) == ["Second", "First"]
    assert "2 of 3 references with the tag" in page
    assert '<a href="/references?tag=design" class="tag">design</a>' in page
    assert 'id="clear-search"' in page


def test_tag_in_the_address_is_read_in_lower_case(client, actions, three):
    page = text_of(client.get("/references?tag=Design"))
    assert re.findall(r'class="reference-title">([^<]*)<', page) == ["Second", "First"]


def test_unknown_tag_lists_nothing(client, actions, three):
    page = text_of(client.get("/references?tag=nothing"))
    assert "No references found." in page


def test_tag_with_spaces_and_special_characters(client, actions, logged_in):
    add(actions, "design & patterns")
    page = text_of(client.get("/references"))
    assert ('<a href="/references?tag=design+%26+patterns" class="tag">design &amp; patterns</a>'
            in page)
    page = text_of(client.get("/references?tag=design+%26+patterns"))
    assert "1 of 1 reference with the tag" in page


def test_search_within_a_tag_keeps_the_tag(client, actions, three):
    page = text_of(client.get("/references?query=second&tag=testing"))
    assert re.findall(r'class="reference-title">([^<]*)<', page) == ["Second"]
    assert '<input type="hidden" name="tag" value="testing" />' in page
    assert re.findall(
        r'class="reference-title">([^<]*)<', text_of(client.get("/references?query=third&tag=java"))
    ) == []


def test_tags_are_not_found_by_the_search(client, actions, three):
    page = text_of(client.get("/references?query=java"))
    assert "No references found." in page


def test_tags_are_not_in_the_bibtex(client, actions, three):
    page = text_of(client.get(f"/references/{three['First'].id}"))
    bibtex = page[page.index('id="bibtex"'):page.index("</pre>")]
    assert "java" not in bibtex
    response = actions.client.post("/references/bib", data={
        "reference_id": str(three["First"].id), "csrf_token": actions.csrf_token(),
    })
    assert "java" not in text_of(response)


# all tags of the list

def all_tags_of(page):
    """The names in the box of the all tags button, or None without the button"""
    if 'id="all-tags"' not in page:
        return None
    box = page[page.index('id="all-tags-box"'):]
    box = box[:box.index("</div>")]
    assert "tag-add" not in box
    links = re.findall(r'<a href="/references\?tag=([^"]*)" class="tag">([^<]*)</a>', box)
    assert all(href == name for href, name in links)
    return [name for _, name in links]


def test_list_has_all_tags_below_the_search_field(client, actions, three):
    page = text_of(client.get("/references"))
    # closed at first, after advanced and before the buttons of the selected references
    assert '<details class="all-tags" id="all-tags">' in page
    assert '<summary class="box-toggle">all tags</summary>' in page
    assert page.index('id="advanced"') < page.index('id="all-tags"')
    assert page.index('id="all-tags"') < page.index('class="selection-actions"')
    assert '<div class="reference-box tags-box all-tags-box" id="all-tags-box">' in page
    assert 'src="/static/all_tags.js"' in page


def test_all_tags_are_in_the_order_of_the_list(client, actions, three):
    assert all_tags_of(text_of(client.get("/references"))) == ["testing", "design", "java"]
    add(actions, "zebra, alpha", title="Fourth")
    assert all_tags_of(text_of(client.get("/references"))) == [
        "testing", "design", "alpha", "java", "zebra"]


@pytest.mark.parametrize("url", [
    "/references?tag=java", "/references?query=second", "/references?query=nothing",
])
def test_all_tags_has_every_tag_also_when_searching(client, actions, three, url):
    assert all_tags_of(text_of(client.get(url))) == ["testing", "design", "java"]


def test_all_tags_follows_the_tags_of_the_references(client, actions, three):
    reference_repository.delete_reference(user_id(actions), three["First"].id)
    assert all_tags_of(text_of(client.get("/references"))) == ["testing", "design"]


def test_all_tags_has_only_the_users_own_tags(client, actions, three):
    actions.logout()
    actions.register("matti")
    add(actions, "mine")
    assert all_tags_of(text_of(client.get("/references"))) == ["mine"]


def test_list_without_tags_has_no_all_tags(client, actions, logged_in):
    add(actions)
    assert all_tags_of(text_of(client.get("/references"))) is None


def test_all_tags_has_a_field_that_filters_the_tags(client, actions, three):
    page = text_of(client.get("/references"))
    box = page[page.index('id="all-tags-box"'):]
    box = box[:box.index("</div>")]
    # the field is hidden without JavaScript, at the top, before the tags
    assert '<p class="tag-filter" hidden>' in box
    assert box.index('id="tag-filter"') < box.index('class="tag"')
    field = re.search(r'<input type="text" id="tag-filter"[^>]*>', box).group(0)
    assert 'placeholder="filter tags"' in field
    # not sent with the search
    assert "name=" not in field
    assert '<label for="tag-filter" class="hidden-label">' in box
    # × is hidden while the field is empty
    assert re.search(r'<button type="button" class="tag-filter-clear" id="clear-tag-filter"\s+'
                     r'aria-label="clear the filter" hidden>×</button>', box)
    assert '<p class="no-matching-tags" id="no-matching-tags" hidden>no matching tags</p>' in box
    # the tags are still in the box in the same order
    assert all_tags_of(page) == ["testing", "design", "java"]


def test_all_tags_script_filters_and_closes_the_box_with_escape(client):
    response = client.get("/static/all_tags.js")
    assert response.status_code == 200
    script = text_of(response)
    assert "Escape" in script
    assert "tag-filter" in script


# adding tags to the references selected on the list

def add_to_selected(actions, reference_ids, tags, csrf_token=None, back="/references"):
    token = actions.csrf_token() if csrf_token is None else csrf_token
    return actions.client.post("/references/tags", data={
        "reference_id": [str(reference_id) for reference_id in reference_ids],
        "tags": tags, "back": back, "csrf_token": token,
    })


def tags_by_title(actions):
    return {reference.title: reference.tags for reference in references(actions)}


def message_after(client, response):
    return html.unescape(text_of(client.get(response.headers["Location"])))


def test_list_has_add_tags_between_select_all_and_create_bib(client, actions, three):
    page = text_of(client.get("/references"))
    assert page.index('id="select-all"') < page.index('id="add-tags"')
    assert page.index('id="add-tags"') < page.index('id="create-bib"')
    # grey until a reference is selected (select.js), and the box is closed
    assert ('<button type="button" class="button" id="add-tags" aria-expanded="false"\n'
            in page)
    button = page[page.index('id="add-tags"'):page.index("add tags</button>")]
    assert "disabled" in button
    box = page[page.index('id="add-tags-box"'):]
    box = box[:box.index("</div>")]
    assert 'class="reference-box add-tags-box" id="add-tags-box" hidden' in page
    # the tags go with the form of the selected references, like create .bib
    assert 'name="tags" id="selected-tags" form="delete-selected-form"' in box
    assert ('<button type="submit" class="text-button" id="save-tags" form="delete-selected-form"'
            in box)
    assert 'formaction="/references/tags">save</button>' in box
    assert re.findall(r'<option value="([^"]*)"></option>', page) == ["testing", "design", "java"]
    for script in ["select.js", "tag_editor.js", "add_tags.js"]:
        assert f'src="/static/{script}"' in page


def test_tags_are_added_to_every_selected_reference(client, actions, three):
    response = add_to_selected(actions, [three["First"].id, three["Third"].id], "Kotlin, testing")
    assert response.status_code == 302
    assert response.headers["Location"] == "/references"
    tags = tags_by_title(actions)
    # the tags the references had are kept, a tag is on a reference once, and the
    # tags are in the order of use: kotlin is now on two references and java on one
    assert tags["First"] == ["testing", "design", "kotlin", "java"]
    assert tags["Third"] == ["testing", "kotlin"]
    assert tags["Second"] == ["testing", "design"]
    assert "Tags added to 2 references" in message_after(client, response)


def test_tags_are_added_to_one_reference(client, actions, three):
    response = add_to_selected(actions, [three["Second"].id], "java")
    assert tags_by_title(actions)["Second"] == ["testing", "design", "java"]
    assert "Tags added to 1 reference" in message_after(client, response)


def test_adding_tags_returns_to_the_same_search(client, actions, three):
    response = add_to_selected(actions, [three["First"].id], "x", back="/references?tag=design")
    assert response.headers["Location"] == "/references?tag=design"


@pytest.mark.parametrize("case", [
    ([], "kotlin", "No references selected"),
    (["First"], "", "No tags given"),
    (["First"], " , ", "No tags given"),
    (["First"], "kotlin, +", '"+" cannot be used as a tag'),
    (["First"], "x" * (TAG_MAX_LENGTH + 1), "at most"),
])
def test_nothing_is_added_when_the_tags_cannot_be_added(client, actions, three, case):
    selected, tags, message = case
    before = tags_by_title(actions)
    response = add_to_selected(actions, [three[title].id for title in selected], tags)
    assert response.headers["Location"] == "/references"
    assert message in message_after(client, response)
    assert tags_by_title(actions) == before


def test_nothing_is_added_when_a_reference_would_get_too_many_tags(client, actions, three):
    add(actions, ", ".join(f"tag{number}" for number in range(TAGS_MAX - 1)), title="Full")
    full = tags_by_title(actions)["Full"]
    response = add_to_selected(
        actions, [three["Third"].id, references(actions)[0].id], "one, two"
    )
    assert f"A reference can have at most {TAGS_MAX} tags" in message_after(client, response)
    # not even to the reference that would have room for them
    assert tags_by_title(actions)["Third"] == ["testing"]
    assert tags_by_title(actions)["Full"] == full


def test_tags_are_not_added_to_references_of_other_users(client, actions, three):
    actions.logout()
    actions.register("matti")
    add(actions, title="Mine")
    mine = references(actions)[0].id
    response = add_to_selected(actions, [three["First"].id, mine], "kotlin")
    assert "Tags added to 1 reference" in message_after(client, response)
    assert tags_by_title(actions) == {"Mine": ["kotlin"]}
    response = add_to_selected(actions, [three["First"].id, 999], "kotlin")
    assert "No references selected" in message_after(client, response)
    actions.logout()
    actions.login("maija")
    assert tags_by_title(actions)["First"] == ["testing", "design", "java"]


def test_adding_tags_to_the_selected_needs_the_csrf_token(client, actions, three):
    response = add_to_selected(actions, [three["First"].id], "kotlin", csrf_token="wrong")
    assert response.status_code == 403
    assert "kotlin" not in tags_in_db()


def test_adding_tags_to_the_selected_needs_a_login(client, actions, three):
    token = actions.csrf_token()
    actions.logout()
    response = add_to_selected(actions, [three["First"].id], "kotlin", csrf_token=token)
    assert response.headers["Location"].startswith("/login")
    assert "kotlin" not in tags_in_db()


def test_add_tags_script_is_served(client):
    response = client.get("/static/add_tags.js")
    assert response.status_code == 200
    assert "Escape" in text_of(response)


# the tags box of the BibTeX page

def test_bibtex_page_has_the_tags_button_after_notes(client, actions, three):
    page = text_of(client.get(f"/references/{three['First'].id}"))
    assert re.search(
        r'<button type="button" class="box-toggle" id="show-tags" data-box="tags-box"\s+'
        r'aria-expanded="false" aria-controls="tags-box">tags</button>', page)
    assert page.index('id="show-notes"') < page.index('id="show-tags"')
    assert '<div class="reference-box tags-box toggled-box" id="tags-box" hidden>' in page
    assert ".tags-box[hidden] { display: flex; }" in page


def test_tags_box_has_every_tag_and_plus(client, actions, three):
    page = text_of(client.get(f"/references/{three['First'].id}"))
    box = page[page.index('id="tags-box"'):page.index('id="remove-tag-form"')]
    names = re.findall(r'<a href="/references\?tag=[^"]*" class="tag-name">([^<]*)</a>', box)
    assert names == ["testing", "design", "java"]
    assert re.findall(r'aria-label="remove the tag ([^"]*)">×</button>', box) == names
    assert ('<button type="button" class="tag tag-add" id="add-tag" '
            'aria-label="add a tag">+</button>') in box
    assert box.index("java") < box.index('id="add-tag"')
    # the field of a new tag is closed by its ×; without JavaScript it is always shown
    assert '<span class="tag tag-new" id="new-tag-box" hidden>' in box
    assert 'aria-label="cancel the new tag">×</button>' in box
    assert ".tag-new[hidden] { display: inline-flex; }" in page
    assert ".tag-cancel { display: none; }" in page


def test_tags_box_without_tags_has_only_plus(client, actions, logged_in):
    add(actions)
    page = text_of(client.get(f"/references/{references(actions)[0].id}"))
    box = page[page.index('id="tags-box"'):page.index('id="remove-tag-form"')]
    assert "tag-name" not in box
    assert 'id="add-tag"' in box


def test_plus_adds_a_tag(client, actions, three):
    response = add_tag(actions, three["Third"].id, " New  Tag ")
    assert response.status_code == 302
    assert response.headers["Location"] == f"/references/{three['Third'].id}#tags-box"
    assert {r.title: r.tags for r in references(actions)}["Third"] == ["testing", "new tag"]


def test_adding_a_tag_twice_keeps_one(client, actions, three):
    add_tag(actions, three["Third"].id, "Testing")
    assert {r.title: r.tags for r in references(actions)}["Third"] == ["testing"]


@pytest.mark.parametrize("tag,message", [
    ("+", '"+" cannot be used as a tag'),
    ("a, b", "Tag cannot contain a comma"),
    ("", "Tag cannot be empty"),
])
def test_invalid_tag_is_not_added_from_the_box(client, actions, three, tag, message):
    add_tag(actions, three["Third"].id, tag)
    assert {r.title: r.tags for r in references(actions)}["Third"] == ["testing"]
    page = text_of(client.get(f"/references/{three['Third'].id}"))
    assert message in html.unescape(page)


def test_box_does_not_add_more_tags_than_allowed(client, actions, logged_in):
    add(actions, ", ".join(f"tag{number}" for number in range(TAGS_MAX)))
    reference_id = references(actions)[0].id
    add_tag(actions, reference_id, "one more")
    assert len(references(actions)[0].tags) == TAGS_MAX


def test_adding_keeps_the_way_back_to_the_list(client, actions, three):
    response = add_tag(actions, three["Third"].id, "x", back="/references?tag=testing")
    assert response.headers["Location"] == (
        f"/references/{three['Third'].id}?back=%2Freferences%3Ftag%3Dtesting#tags-box"
    )


def test_removing_a_tag_from_the_box(client, actions, three):
    response = remove_tag(actions, three["Second"].id, "design")
    assert response.headers["Location"] == f"/references/{three['Second'].id}#tags-box"
    assert {r.title: r.tags for r in references(actions)}["Second"] == ["testing"]
    # design is still on the first reference
    assert "design" in tags_in_db()


def test_removing_the_last_use_removes_the_tag(client, actions, three):
    remove_tag(actions, three["First"].id, "java")
    assert tags_in_db() == ["design", "testing"]


@pytest.mark.parametrize("send", [add_tag, remove_tag])
def test_tag_changes_need_the_csrf_token(client, actions, three, send):
    assert send(actions, three["First"].id, "java", csrf_token="wrong").status_code == 403
    assert three["First"].tags == {r.title: r.tags for r in references(actions)}["First"]


@pytest.mark.parametrize("send", [add_tag, remove_tag])
def test_tags_of_another_user_cannot_be_changed(client, actions, three, send):
    actions.logout()
    actions.register("matti")
    assert send(actions, three["First"].id, "java").status_code == 404
    assert send(actions, 999, "java").status_code == 404


@pytest.mark.parametrize("send", [add_tag, remove_tag])
def test_tag_changes_need_a_login(client, actions, three, send):
    token = actions.csrf_token()
    actions.logout()
    response = send(actions, three["First"].id, "java", csrf_token=token)
    assert response.headers["Location"].startswith("/login")


def test_bibtex_page_suggests_the_tags_of_the_user(client, actions, three):
    page = text_of(client.get(f"/references/{three['Third'].id}"))
    assert re.findall(r'<option value="([^"]*)"></option>', page) == ["testing", "design", "java"]
    assert 'list="tag-suggestions"' in page


def test_scripts_are_served(client):
    for name in ["tag_editor.js", "tag_overflow.js"]:
        assert client.get(f"/static/{name}").status_code == 200


def test_book_keeps_its_tags_when_its_type_changes(client, actions, logged_in):
    add(actions, "books", **BOOK)
    reference = references(actions)[0]
    misc = dict(BOOK)
    misc["entry_type"] = "misc"
    edit(actions, reference.id, "books", **misc)
    assert references(actions)[0].tags == ["books"]
