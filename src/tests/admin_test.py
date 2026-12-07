import html
import re

import pytest
from sqlalchemy import text

import admin
from config import db
from repositories import reference_repository, tag_repository, user_repository
from app import app
from tests.conftest import PASSWORD, Actions
from util import UserInputError

ADMIN_PASSWORD = "admin-password"


def text_of(response):
    return html.unescape(response.get_data(as_text=True))


def count(table):
    return db.session.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


@pytest.fixture
def admin_user():
    return user_repository.create_user("boss", ADMIN_PASSWORD, is_admin=True)


@pytest.fixture
def as_admin(actions, admin_user):
    actions.login("boss", ADMIN_PASSWORD)
    return admin_user


@pytest.fixture
def two_browsers():
    """One browser for an ordinary user and another for the administrator"""
    return Actions(app.test_client()), Actions(app.test_client())


def add_user_with_references(actions, username, references=1):
    actions.register(username)
    for number in range(references):
        actions.add_reference(title=f"Book {number}", tags="classics")
    user_id = actions.session()["user_id"]
    actions.logout()
    return user_id


def delete_user(actions, user_id, csrf_token=None):
    return actions.client.post(f"/users/{user_id}/delete", data={
        "csrf_token": actions.csrf_token() if csrf_token is None else csrf_token,
    })


# the command that creates an administrator

def answers(*values):
    values = iter(values)
    return lambda prompt: next(values)


def test_command_creates_an_administrator(capsys):
    assert admin.main(["boss"], ask=answers(ADMIN_PASSWORD, ADMIN_PASSWORD)) == 0
    assert "Administrator boss created" in capsys.readouterr().out
    user = user_repository.check_login("boss", ADMIN_PASSWORD)
    assert user.is_admin


def test_command_sets_a_new_password_for_an_administrator(capsys, admin_user):
    assert admin.main(["boss"], ask=answers("new-password", "new-password")) == 0
    assert "New password set for the administrator boss" in capsys.readouterr().out
    assert user_repository.check_login("boss", ADMIN_PASSWORD) is None
    assert user_repository.check_login("boss", "new-password").is_admin
    assert count("users") == 1


def test_command_does_not_make_an_ordinary_user_an_administrator(capsys, actions):
    actions.register("maija")
    assert admin.main(["maija"], ask=answers(ADMIN_PASSWORD, ADMIN_PASSWORD)) == 1
    assert "maija is an ordinary user and cannot be made an administrator" \
        in capsys.readouterr().err
    user = user_repository.check_login("maija", PASSWORD)
    assert not user.is_admin


@pytest.mark.parametrize("username,password,confirmation,message", [
    ("boss", "short", "short", "Password must be 8-100 characters long"),
    ("boss", ADMIN_PASSWORD, "other-password", "Passwords do not match"),
    ("b", ADMIN_PASSWORD, ADMIN_PASSWORD, "Username must be 3-30 characters long"),
    ("bo ss", ADMIN_PASSWORD, ADMIN_PASSWORD,
     "Username can only contain letters, numbers and the characters _ - ."),
])
def test_command_checks_the_username_and_the_password(username, password, confirmation,
                                                      message):
    with pytest.raises(UserInputError, match=f"^{re.escape(message)}$"):
        admin.set_admin(username, password, confirmation)
    assert count("users") == 0


def test_command_needs_one_username(capsys):
    assert admin.main([], ask=answers()) == 2
    assert admin.main(["a", "b"], ask=answers()) == 2
    assert "Usage: uv run python src/admin.py <username>" in capsys.readouterr().err


def test_test_route_creates_the_administrator_of_the_robot_tests_once(client):
    for _ in range(2):
        assert client.get("/create_test_admin").get_json() == {"message": "admin created"}
    assert user_repository.check_login("admin", "admin-password").is_admin
    assert count("users") == 1


# what an administrator sees

def test_administrator_goes_to_the_users_page_after_logging_in(actions, admin_user):
    response = actions.login("boss", ADMIN_PASSWORD)
    assert response.headers["Location"] == "/"
    assert actions.client.get("/").headers["Location"] == "/users"
    assert actions.session()["is_admin"] is True


def test_ordinary_user_goes_to_the_references(actions):
    actions.register("maija")
    assert actions.client.get("/").headers["Location"] == "/references"
    assert actions.session()["is_admin"] is False


def test_administrator_has_only_users_in_the_top_bar(client, as_admin):
    page = text_of(client.get("/users"))
    nav = page[page.index('<div class="nav-left">'):page.index('<div class="nav-center">')]
    assert '<a href="/users" class="active" aria-current="page">users</a>' in nav
    assert 'href="/add"' not in nav
    assert 'href="/references"' not in nav
    assert 'href="/profile"' in page
    assert 'href="/logout"' in page


def test_ordinary_user_has_no_users_in_the_top_bar(client, actions):
    actions.register("maija")
    page = text_of(client.get("/references"))
    assert 'href="/users"' not in page
    assert 'href="/add"' in page


@pytest.mark.parametrize("method,url", [
    ("get", "/add"),
    ("post", "/add"),
    ("get", "/references"),
    ("get", "/references/1"),
    ("get", "/references/1/edit"),
    ("post", "/references/1/edit"),
    ("post", "/references/1/notes"),
    ("post", "/references/1/tags"),
    ("post", "/references/1/tags/remove"),
    ("post", "/references/1/delete"),
    ("post", "/references/delete"),
    ("post", "/references/tags"),
    ("post", "/references/bib"),
    ("post", "/profile/delete"),
])
def test_administrator_has_no_references(client, as_admin, method, url):
    response = getattr(client, method)(url, data={"title": "Clean Code"})
    assert response.status_code == 302
    assert response.headers["Location"] == "/users"
    assert count("bib_references") == 0


def test_administrator_profile_has_no_delete_account(client, as_admin):
    page = text_of(client.get("/profile"))
    assert '<h1 class="profile-name" id="profile-name">boss</h1>' in page
    assert 'id="change-password"' in page
    assert 'id="theme"' in page
    assert 'id="delete-account"' not in page


def test_administrator_changes_the_password_on_the_profile_page(actions, as_admin):
    response = actions.client.post("/profile/password", data={
        "current_password": ADMIN_PASSWORD, "password": "new-password",
        "password_confirmation": "new-password", "csrf_token": actions.csrf_token(),
    })
    assert response.headers["Location"] == "/profile"
    assert user_repository.check_login("boss", "new-password").is_admin


def test_registering_makes_an_ordinary_user(actions):
    actions.register("maija")
    assert not user_repository.get_user(actions.session()["user_id"]).is_admin


def test_is_admin_in_the_form_does_not_make_an_administrator(actions):
    actions.client.post("/register", data={
        "username": "maija", "password": PASSWORD, "password_confirmation": PASSWORD,
        "is_admin": "1",
    })
    assert not user_repository.get_user(actions.session()["user_id"]).is_admin


# the users page

def test_users_page_lists_every_user_with_the_references(client, actions, admin_user):
    add_user_with_references(actions, "maija", 2)
    add_user_with_references(actions, "matti", 1)
    add_user_with_references(actions, "aino", 0)
    actions.login("boss", ADMIN_PASSWORD)
    page = text_of(client.get("/users"))
    assert "<title>Users · bibtexgen</title>" in page
    names = re.findall(r'<span class="user-name">([^<]*)</span>', page)
    assert names == ["aino", "boss", "maija", "matti"]
    infos = re.findall(r'<span class="muted user-info">([^<]*)</span>', page)
    assert infos == ["0 references", "admin", "2 references", "1 reference"]


def test_only_ordinary_users_have_delete(client, actions, admin_user):
    maija = add_user_with_references(actions, "maija")
    actions.login("boss", ADMIN_PASSWORD)
    page = text_of(client.get("/users"))
    assert f'action="/users/{maija}/delete"' in page
    assert f'action="/users/{admin_user.id}/delete"' not in page
    assert page.count(">delete</button>") == 1
    assert "return confirm('Delete the user ' + this.dataset.username + " \
           "' and all their references?')" in page
    assert 'data-username="maija"' in page


def test_users_page_is_only_for_administrators(client, actions):
    actions.register("maija")
    assert client.get("/users").status_code == 403


def test_users_page_needs_logging_in(client):
    assert client.get("/users").headers["Location"] == "/login"


# deleting a user

def test_administrator_deletes_a_user_with_the_references_and_tags(client, actions,
                                                                   admin_user):
    maija = add_user_with_references(actions, "maija", 2)
    matti = add_user_with_references(actions, "matti", 1)
    actions.login("boss", ADMIN_PASSWORD)
    response = delete_user(actions, maija)
    assert response.headers["Location"] == "/users"
    page = text_of(client.get("/users"))
    assert "User maija deleted" in page
    assert user_repository.get_user(maija) is None
    assert reference_repository.get_references(maija) == []
    assert tag_repository.get_tags(maija) == []
    # the others keep their data, and the administrator stays logged in
    assert len(reference_repository.get_references(matti)) == 1
    assert tag_repository.get_tags(matti) == ["classics"]
    assert count("reference_tags") == 1
    assert actions.session()["user_id"] == admin_user.id


def test_deleted_user_is_logged_out_and_cannot_log_in(two_browsers, admin_user):
    maija_client, admin_actions = two_browsers
    maija_client.register("maija")
    maija = maija_client.session()["user_id"]
    admin_actions.login("boss", ADMIN_PASSWORD)
    delete_user(admin_actions, maija)
    assert maija_client.client.get("/references").headers["Location"] == "/login"
    assert "user_id" not in maija_client.session()
    maija_client.login("maija")
    assert "user_id" not in maija_client.session()


def test_administrator_is_not_deleted(actions, as_admin):
    other = user_repository.create_user("chief", ADMIN_PASSWORD, is_admin=True)
    assert delete_user(actions, other.id).status_code == 403
    assert delete_user(actions, as_admin.id).status_code == 403
    assert count("users") == 2


def test_unknown_user_is_not_found(actions, as_admin):
    assert delete_user(actions, 999).status_code == 404


def test_deleting_a_user_needs_the_csrf_token(actions, admin_user):
    maija = add_user_with_references(actions, "maija")
    actions.login("boss", ADMIN_PASSWORD)
    assert delete_user(actions, maija, csrf_token="wrong").status_code == 403
    assert user_repository.get_user(maija)


def test_ordinary_user_cannot_delete_users(actions):
    matti = add_user_with_references(actions, "matti")
    actions.register("maija")
    assert delete_user(actions, matti).status_code == 403
    assert user_repository.get_user(matti)


def test_deleting_a_user_needs_logging_in(client, actions):
    matti = add_user_with_references(actions, "matti")
    assert client.post(f"/users/{matti}/delete").headers["Location"] == "/login"
    assert user_repository.get_user(matti)
