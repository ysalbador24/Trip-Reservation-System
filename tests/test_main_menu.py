import pytest


def test_menu_loads(client):
    assert client.get("/").status_code == 200


def test_menu_has_reserve_option(client):
    html = client.get("/").get_data(as_text=True)
    assert "Reserve a Seat" in html and 'href="/reserve"' in html


def test_menu_has_admin_option(client):
    # Passes with a live link once Role 4 adds /admin/login, otherwise shows "coming soon".
    html = client.get("/").get_data(as_text=True)
    assert "Administrator Login" in html
    if client.get("/admin/login").status_code == 200:
        assert 'href="/admin/login"' in html


def test_reserve_link_works(client):
    assert client.get("/reserve").status_code == 200


@pytest.mark.parametrize("url", ["/reserve"])
def test_pages_link_back_to_main_menu(client, url):
    assert 'href="/"' in client.get(url).get_data(as_text=True)
