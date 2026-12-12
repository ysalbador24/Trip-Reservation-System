
from flask import Blueprint, render_template, request
from models import db, Reservation
from seating import build_seating_chart, get_cost_matrix
from sqlalchemy.exc import SQLAlchemyError

reservations_bp = Blueprint("reservations", __name__)

RESERVATION_KEY = "INFOTC4320"


def generate_eticket(first_name):
    """Alternate letters of the first name with INFOTC4320, then add the leftovers
    (Alice -> AIlNiFcOeTC4320), matching the codes in reservations.db."""
    name = "".join(first_name.split())
    code = []
    for i in range(max(len(name), len(RESERVATION_KEY))):
        if i < len(name):
            code.append(name[i])
        if i < len(RESERVATION_KEY):
            code.append(RESERVATION_KEY[i])
    return "".join(code)


@reservations_bp.route("/reserve", methods=["GET", "POST"])
def reserve():
    error = None

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()

        try:
            row = int(request.form.get("seat_row", "")) - 1
            col = int(request.form.get("seat_column", "")) - 1

            if not first_name or not last_name:
                error = "Please enter your first and last name."

            elif not (0 <= row < 12 and 0 <= col < 4):
                error = "Invalid seat selection."

            elif Reservation.query.filter_by(
                seatRow=row, seatColumn=col
            ).first():
                error = "This seat is already reserved."

            else:
                ticket = generate_eticket(first_name)

                reservation = Reservation(
                    passengerName=f"{first_name} {last_name}",
                    seatRow=row,
                    seatColumn=col,
                    eTicketNumber=ticket
                )

                db.session.add(reservation)
                db.session.commit()

                return render_template(
                    "confirmation.html",
                    reservation=reservation,
                    price=get_cost_matrix()[row][col]
                )

        except (ValueError, TypeError):
            error = "Please select a valid row and column."

        except SQLAlchemyError:
            db.session.rollback()
            error = "Unable to save reservation. Please try again."

    return render_template(
        "reserve.html",
        chart=build_seating_chart(),
        costs=get_cost_matrix(),
        error=error
    )
