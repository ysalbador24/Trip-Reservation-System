
from flask import Blueprint, render_template, request
from models import db, Reservation
from seating import build_seating_chart, get_cost_matrix
from uuid import uuid4
from sqlalchemy.exc import SQLAlchemyError

reservations_bp = Blueprint("reservations", __name__)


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
                ticket = uuid4().hex.upper()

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
