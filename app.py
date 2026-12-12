"""Trip Reservation System - Flask application and admin portal.

The app uses the existing SQLAlchemy models and reservations.db supplied
with the team project. Reservation seatRow/seatColumn values are 0-indexed.
"""

import os
import secrets
from functools import wraps

from flask import (
    Flask, flash, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash

from models import Admin, Reservation, db

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI="sqlite:///" + os.path.join(BASE_DIR, "reservations.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # Professor-provided seat prices: columns A-D, repeated for 12 rows.
    def get_cost_matrix():
        return [[100, 75, 50, 100] for _ in range(12)]

    def admin_required(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "admin_username" not in session:
                flash("Please log in to access the admin portal.", "warning")
                return redirect(url_for("admin_login"))
            return view(*args, **kwargs)
        return wrapped_view

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if "admin_username" in session:
            return redirect(url_for("admin_dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            admin = db.session.get(Admin, username) if username else None

            valid_password = False
            if admin:
                stored_password = admin.password or ""
                # The supplied team database stores plain-text passwords.
                # Also accept Werkzeug hashes if the team migrates credentials.
                if stored_password.startswith(("scrypt:", "pbkdf2:")):
                    try:
                        valid_password = check_password_hash(stored_password, password)
                    except (ValueError, TypeError):
                        valid_password = False
                else:
                    valid_password = secrets.compare_digest(stored_password, password)

            if admin and valid_password:
                session.clear()
                session["admin_username"] = admin.username
                flash("You are now logged in.", "success")
                return redirect(url_for("admin_dashboard"))

            flash("Invalid username or password. Please try again.", "error")

        return render_template("admin_login.html")

    @app.route("/admin")
    @admin_required
    def admin_dashboard():
        reservations = Reservation.query.order_by(Reservation.seatRow, Reservation.seatColumn).all()
        occupied = {
            (reservation.seatRow, reservation.seatColumn): reservation
            for reservation in reservations
        }
        prices = get_cost_matrix()
        total_sales = sum(
            prices[r.seatRow][r.seatColumn]
            for r in reservations
            if 0 <= r.seatRow < 12 and 0 <= r.seatColumn < 4
        )
        seating_chart = []
        for row_index in range(12):
            chart_row = []
            for column_index in range(4):
                chart_row.append({
                    "row_number": row_index + 1,
                    "column_letter": "ABCD"[column_index],
                    "price": prices[row_index][column_index],
                    "reservation": occupied.get((row_index, column_index)),
                })
            seating_chart.append(chart_row)

        return render_template(
            "admin_dashboard.html",
            reservations=reservations,
            seating_chart=seating_chart,
            total_sales=total_sales,
            occupied_count=len(occupied),
            available_count=48 - len(occupied),
            admin_username=session.get("admin_username"),
        )

    @app.route("/admin/delete/<int:reservation_id>", methods=["POST"])
    @admin_required
    def delete_reservation(reservation_id):
        reservation = db.session.get(Reservation, reservation_id)
        if reservation is None:
            flash("That reservation could not be found. It may already have been deleted.", "warning")
        else:
            passenger_name = reservation.passengerName
            db.session.delete(reservation)
            try:
                db.session.commit()
                flash(f"Reservation for {passenger_name} was deleted.", "success")
            except Exception:
                db.session.rollback()
                app.logger.exception("Unable to delete reservation %s", reservation_id)
                flash("The reservation could not be deleted. Please try again.", "error")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/logout", methods=["POST"])
    def admin_logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("home"))

    # Make the pricing helper available to tests and future team routes.
    app.get_cost_matrix = get_cost_matrix
    return app


app = create_app()

if __name__ == "__main__":
    # host=0.0.0.0 makes the app reachable from the Docker host.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
