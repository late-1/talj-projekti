import html

import pytest
from sqlalchemy import text

from config import db
from repositories import reference_repository, tag_repository, user_repository
from tests.conftest import PASSWORD

NEW_PASSWORD = "another-password"


@pytest.fixture
def logged_in(actions):
    actions.register("maija")


def text_of(response):
    return html.unescape(response.get_data(as_text=True))


def change_password(actions, current=PASSWORD, password=NEW_PASSWORD, confirmation=None,
                    csrf_token=None):
    return actions.client.post("/profile/password", data={
        "current_password": current,
        "password": password,
        "password_confirmation": password if confirmation is None else confirmation,
        "csrf_token": actions.csrf_token() if csrf_token is None else csrf_token,
    })


def delete_account(actions, password=PASSWORD, csrf_token=None):
    return actions.client.post("/profile/delete", data={
        "password": password,
        "csrf_token": actions.csrf_token() if csrf_token is None else csrf_token,
    })


def count(table):
    return db.session.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


# the page and the top bar

def test_top_bar_has_profile_left_of_log_out(client, logged_in):
    page = text_of(client.get("/references"))
    assert page.index('<a href="/profile" >profile</a>') < page.index('href="/logout"')


def test_profile_is_underlined_on_the_profile_page(client, logged_in):
    page = text_of(client.get("/profile"))
    assert '<a href="/profile" class="active" aria-current="page">profile</a>' in page
    assert '<a href="/add" >add</a>' in page


def test_profile_page_needs_logging_in(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_profile_page_has_the_username_on_top_and_then_the_sections(client, logged_in):
    page = text_of(client.get("/profile"))
    assert "<title>Profile · bibtexgen</title>" in page
    assert '<h1 class="profile-name" id="profile-name">maija</h1>' in page
    order = ['id="profile-name"', 'id="change-password"', 'id="delete-account"', 'id="theme"']
    places = [page.index(part) for part in order]
    assert places == sorted(places)
    for heading in ["change password", "delete account", "theme"]:
        assert f">{heading}</h2>" in page


def test_change_password_form_has_the_fields(client, logged_in):
    page = text_of(client.get("/profile"))
    assert 'action="/profile/password"' in page
    for name in ["current_password", "password", "password_confirmation"]:
        assert f'name="{name}"' in page
    assert '<label for="password">new password (at least 8 characters)</label>' in page
    assert 'value="change password"' in page


def test_delete_account_form_warns_and_asks_for_the_password(client, logged_in):
    page = text_of(client.get("/profile"))
    assert 'action="/profile/delete"' in page
    assert "Deletes your account and all your references, tags and notes." in page
    assert "This cannot be undone." in page
    assert 'id="delete_password"' in page
    assert "return confirm('Delete your account and all your references?')" in page
    assert 'value="delete account"' in page


# changing the password

def test_password_is_changed(client, actions, logged_in):
    response = change_password(actions)
    assert response.headers["Location"] == "/profile"
    assert "Password changed" in text_of(client.get("/profile"))
    # the user stays logged in
    assert actions.session().get("user_id")
    actions.logout()
    # the old password does not work any more, the new one does
    actions.login("maija", PASSWORD)
    assert "user_id" not in actions.session()
    actions.login("maija", NEW_PASSWORD)
    assert actions.session().get("user_id")


@pytest.mark.parametrize("case,message", [
    (("wrong-password", NEW_PASSWORD, None), "Current password is wrong"),
    (("", NEW_PASSWORD, None), "Current password is wrong"),
    ((PASSWORD, "short", None), "Password must be 8-100 characters long"),
    ((PASSWORD, "x" * 101, None), "Password must be 8-100 characters long"),
    ((PASSWORD, NEW_PASSWORD, "something-else"), "Passwords do not match"),
])
def test_password_is_not_changed_on_errors(client, actions, logged_in, case, message):
    """case: the current password, the new one and its confirmation"""
    response = change_password(actions, *case)
    assert response.headers["Location"] == "/profile"
    page = text_of(client.get("/profile"))
    assert message in page
    assert "Password changed" not in page
    assert user_repository.check_password(actions.session()["user_id"], PASSWORD)


def test_changing_the_password_needs_the_csrf_token(actions, logged_in):
    assert change_password(actions, csrf_token="wrong").status_code == 403
    assert user_repository.check_password(actions.session()["user_id"], PASSWORD)


def test_changing_the_password_needs_logging_in(client):
    response = client.post("/profile/password", data={"password": NEW_PASSWORD})
    assert response.headers["Location"] == "/login"


def test_changing_the_password_changes_only_the_own_password(actions, logged_in):
    actions.logout()
    actions.register("matti")
    change_password(actions)
    actions.logout()
    actions.login("maija", PASSWORD)
    assert actions.session().get("user_id")


# deleting the account

def add_reference_with_tags(actions):
    actions.add_reference(tags="classics, design", notes="Read it")


def test_account_is_deleted_with_its_references_and_tags(client, actions, logged_in):
    add_reference_with_tags(actions)
    user_id = actions.session()["user_id"]
    response = delete_account(actions)
    assert response.headers["Location"] == "/login"
    assert "user_id" not in actions.session()
    assert "Account deleted" in text_of(client.get("/login"))
    assert user_repository.get_user(user_id) is None
    assert reference_repository.get_references(user_id) == []
    assert tag_repository.get_tags(user_id) == []
    assert count("reference_tags") == 0


def test_deleted_user_cannot_log_in_and_the_username_is_free(actions, logged_in):
    delete_account(actions)
    actions.login("maija", PASSWORD)
    assert "user_id" not in actions.session()
    actions.register("maija", NEW_PASSWORD)
    assert actions.session().get("user_id")


def test_other_users_keep_their_references_and_tags(actions, logged_in):
    add_reference_with_tags(actions)
    actions.logout()
    actions.register("matti")
    add_reference_with_tags(actions)
    matti = actions.session()["user_id"]
    actions.logout()
    actions.login("maija")
    delete_account(actions)
    assert len(reference_repository.get_references(matti)) == 1
    assert tag_repository.get_tags(matti) == ["classics", "design"]
    assert count("users") == 1
    assert count("reference_tags") == 2


@pytest.mark.parametrize("password", ["wrong-password", ""])
def test_account_is_not_deleted_with_a_wrong_password(client, actions, logged_in, password):
    add_reference_with_tags(actions)
    user_id = actions.session()["user_id"]
    response = delete_account(actions, password)
    assert response.headers["Location"] == "/profile"
    assert "Wrong password, the account was not deleted" in text_of(client.get("/profile"))
    assert actions.session()["user_id"] == user_id
    assert len(reference_repository.get_references(user_id)) == 1


def test_deleting_the_account_needs_the_csrf_token(actions, logged_in):
    assert delete_account(actions, csrf_token="wrong").status_code == 403
    assert count("users") == 1


def test_deleting_the_account_needs_logging_in(client):
    response = client.post("/profile/delete", data={"password": PASSWORD})
    assert response.headers["Location"] == "/login"
