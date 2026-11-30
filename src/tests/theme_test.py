import re

import pytest

from util import DEFAULT_THEME, THEMES, local_url, theme_of


@pytest.fixture
def logged_in(actions):
    actions.register("maija")


def text_of(response):
    return response.get_data(as_text=True)


def page_theme(page):
    return re.search(r'<html lang="en" data-theme="([^"]*)">', page).group(1)


def menu_of(page):
    start = page.index('<details class="theme-menu" id="theme-menu">')
    return page[start:page.index("</details>", start)]


# the themes and the address to return to

def test_themes_are_in_the_order_of_the_menu():
    assert THEMES == ["dark", "light", "purple", "blue", "green"]
    assert DEFAULT_THEME == "light"


@pytest.mark.parametrize("value,expected", [
    ("dark", "dark"), ("light", "light"), ("purple", "purple"), ("blue", "blue"),
    ("green", "green"), (None, "light"), ("", "light"), ("Dark", "light"), ("red", "light"),
])
def test_theme_of(value, expected):
    assert theme_of(value) == expected


@pytest.mark.parametrize("url,expected", [
    ("/references", "/references"),
    ("/references?query=clean+code&type=book", "/references?query=clean+code&type=book"),
    ("/add?", "/add"),
    ("/references/5/edit?back=%2Freferences", "/references/5/edit?back=%2Freferences"),
    ("", "/"),
    (None, "/"),
    ("https://example.com/", "/"),
    ("//example.com/", "/"),
    ("/\\example.com", "/"),
    ("javascript:alert(1)", "/"),
    ("references", "/"),
])
def test_local_url_accepts_only_pages_of_the_application(url, expected):
    assert local_url(url) == expected


# choosing a theme

def test_pages_are_light_by_default(client, logged_in):
    assert page_theme(text_of(client.get("/references"))) == "light"
    assert page_theme(text_of(client.get("/add"))) == "light"


@pytest.mark.parametrize("theme", THEMES)
def test_chosen_theme_is_stored_in_a_cookie(client, logged_in, theme):
    response = client.get(f"/theme/{theme}?next=/add")
    assert response.status_code == 302
    assert response.headers["Location"] == "/add"
    cookie = response.headers["Set-Cookie"]
    assert cookie.startswith(f"theme={theme};")
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie
    assert f"Max-Age={365 * 24 * 60 * 60}" in cookie
    assert page_theme(text_of(client.get("/references"))) == theme


def test_theme_stays_until_another_is_chosen(client, logged_in):
    client.get("/theme/dark?next=/")
    assert page_theme(text_of(client.get("/add"))) == "dark"
    client.get("/theme/light?next=/")
    assert page_theme(text_of(client.get("/add"))) == "light"


def test_choosing_a_theme_returns_to_the_same_search(client, logged_in):
    response = client.get("/theme/dark?next=" + "/references%3Fquery%3Dclean%26type%3Dbook")
    assert response.headers["Location"] == "/references?query=clean&type=book"


@pytest.mark.parametrize("next_url", ["https://example.com/", "//example.com/", ""])
def test_choosing_a_theme_does_not_lead_to_another_site(client, logged_in, next_url):
    response = client.get("/theme/dark", query_string={"next": next_url})
    assert response.headers["Location"] == "/"


def test_unknown_theme_is_not_found(client, logged_in):
    response = client.get("/theme/red?next=/add")
    assert response.status_code == 404
    assert "Set-Cookie" not in response.headers


def test_unknown_theme_in_the_cookie_is_light(client, logged_in):
    client.set_cookie("theme", "red")
    assert page_theme(text_of(client.get("/references"))) == "light"


def test_theme_needs_no_login(client):
    response = client.get("/theme/dark?next=/login")
    assert response.headers["Location"] == "/login"
    assert page_theme(text_of(client.get("/login"))) == "dark"


# the theme menu of the top bar

def test_top_bar_has_the_theme_menu_left_of_log_out(client, logged_in):
    page = text_of(client.get("/references?query=clean"))
    assert page.index('id="theme-menu"') < page.index('href="/logout"')
    menu = menu_of(page)
    assert "<summary>theme</summary>" in menu
    links = re.findall(r'<a href="/theme/([^?"]*)\?next=([^"]*)" id="theme-\1"', menu)
    assert [name for name, _ in links] == THEMES
    # every link returns to the page where the menu was
    assert {next_url for _, next_url in links} == {"%2Freferences%3Fquery%3Dclean"}
    assert 'src="/static/theme_menu.js"' in page


def test_menu_is_closed_at_first(client, logged_in):
    page = text_of(client.get("/references"))
    assert '<details class="theme-menu" id="theme-menu">' in page


@pytest.mark.parametrize("theme", THEMES)
def test_chosen_theme_is_marked_in_the_menu(client, logged_in, theme):
    client.get(f"/theme/{theme}?next=/")
    menu = menu_of(text_of(client.get("/references")))
    active = re.findall(r'id="theme-([^"]*)" class="active" aria-current="true"', menu)
    assert active == [theme]


def test_pages_without_the_top_bar_have_no_menu(client):
    page = text_of(client.get("/login"))
    assert 'id="theme-menu"' not in page
    assert "theme_menu.js" not in page


def test_every_theme_has_its_colors(client):
    css = text_of(client.get("/static/main.css"))
    for theme in THEMES:
        if theme != DEFAULT_THEME:
            block = css[css.index(f':root[data-theme="{theme}"] {{'):]
            block = block[:block.index("}")]
            # the dark themes tell the browser to draw its own parts dark too
            assert "color-scheme: dark;" in block
            for name in ["--text", "--muted", "--line", "--background",
                         "--selected-background"]:
                assert f"{name}:" in block


def test_theme_menu_script_is_served(client):
    response = client.get("/static/theme_menu.js")
    assert response.status_code == 200
    assert "Escape" in text_of(response)
