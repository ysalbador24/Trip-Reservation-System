"""Tests for the admin portal (Role 4) and the e-ticket code."""
from models import Reservation
from reservations import generate_eticket


def login(client, user="admin1", pw="12345"):
    return client.post("/admin/login", data={"username": user, "password": pw}, follow_redirects=True)


def test_eticket_matches_provided_data():
    assert generate_eticket("Alice") == "AIlNiFcOeTC4320"
    assert generate_eticket("Truman") == "TIrNuFmOaTnC4320"


def test_admin_requires_login(client):
    assert client.get("/admin").status_code == 302


def test_bad_login_rejected(client):
    assert "Invalid username or password" in login(client, pw="wrong").get_data(as_text=True)


def test_blank_login_rejected(client):
    assert "username and a password" in login(client, user="", pw="").get_data(as_text=True)


def test_admin_dashboard_shows_sales_and_list(client):
    html = login(client).get_data(as_text=True)
    assert "$700.00" in html and "AIlNiFcOeTC4320" in html and "Delete" in html


def test_delete_reservation(client):
    from app import app
    login(client)
    html = client.post("/admin/delete/1", follow_redirects=True).get_data(as_text=True)
    assert "was deleted" in html and "$650.00" in html
    with app.app_context():
        assert Reservation.query.count() == 8


def test_menu_links_to_admin_login(client):
    assert 'href="/admin/login"' in client.get("/").get_data(as_text=True)


def test_unknown_page_does_not_crash(client):
    r = client.get("/does-not-exist")
    assert r.status_code == 404 and 'href="/"' in r.get_data(as_text=True)
