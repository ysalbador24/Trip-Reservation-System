"""Tests for the team's reservation and seating features (Roles 2 and 3)."""
import pytest

from models import Reservation
from seating import build_seating_chart, calculate_total_sales, get_cost_matrix


def book(client, first="Eli", last="Bush", row="2", col="2"):
    return client.post("/reserve", data={"first_name": first, "last_name": last,
                                         "seat_row": row, "seat_column": col})


def count():
    from app import app
    with app.app_context():
        return Reservation.query.count()


def test_cost_matrix_shape_and_prices():
    m = get_cost_matrix()
    assert len(m) == 12 and all(row == [100, 75, 50, 100] for row in m)


def test_chart_loads_initial_reservations():
    from app import app
    with app.app_context():
        chart = build_seating_chart()
    assert len(chart) == 12 and all(len(r) == 4 for r in chart)
    assert sum(cell == "X" for row in chart for cell in row) == 9
    assert chart[0][2] == "X"  # Alice


def test_total_sales_for_provided_data():
    from app import app
    with app.app_context():
        assert calculate_total_sales() == 700


def test_reserve_page_shows_form_and_chart(client):
    html = client.get("/reserve").get_data(as_text=True)
    assert 'name="first_name"' in html and 'name="seat_row"' in html and "seating-chart" in html


def test_valid_reservation_saved_and_confirmed(client):
    r = book(client)
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Eli Bush" in html
    assert count() == 10
    assert 'href="/"' in html  # confirmation links back to main menu


def test_confirmation_shows_price(client):
    assert "75" in book(client, row="2", col="2").get_data(as_text=True)


def test_taken_seat_rejected(client):
    assert "already reserved" in book(client, row="1", col="3").get_data(as_text=True)
    assert count() == 9


@pytest.mark.parametrize("row,col", [("0", "1"), ("13", "1"), ("1", "0"), ("1", "5"), ("x", "1"), ("", "")])
def test_invalid_seat_rejected(client, row, col):
    book(client, row=row, col=col)
    assert count() == 9


def test_blank_name_rejected(client):
    assert "first and last name" in book(client, first=" ").get_data(as_text=True)
    assert count() == 9


def test_total_after_booking(client):
    from app import app
    book(client, row="1", col="1")  # $100
    with app.app_context():
        assert calculate_total_sales() == 800
