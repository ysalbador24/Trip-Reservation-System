"""Trip Reservation System - IT 4320 Final Project.

Main menu (Role 1), seating chart (Role 2), reservations (Role 3, reservations.py)
and admin portal (Role 4).
"""
import os
import secrets
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from models import Admin, Reservation, db
from reservations import reservations_bp
from seating import get_cost_matrix

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "development-secret")

DB_PATH = os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "reservations.db")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + DB_PATH
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(reservations_bp)


# ---------- Main menu (Role 1) ----------
@app.route("/", endpoint="home")
def index():
    admin_ready = any(r.rule == "/admin/login" for r in app.url_map.iter_rules())
    return render_template("index.html", admin_ready=admin_ready)


# ---------- Admin portal (Role 4) ----------
def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "admin_username" not in session:
            flash("Please log in to access the admin portal.", "warning")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if "admin_username" in session:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both a username and a password.", "error")
            return render_template("admin_login.html")

        admin = db.session.get(Admin, username)
        valid_password = False
        if admin:
            stored_password = admin.password or ""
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
    occupied = {(r.seatRow, r.seatColumn): r for r in reservations}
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


# ---------- Error pages so the app never crashes ----------
@app.errorhandler(404)
def not_found(_e):
    return '<h1>Page not found</h1><p><a href="/">Return to Main Menu</a></p>', 404


@app.errorhandler(500)
def server_error(_e):
    return '<h1>Something went wrong</h1><p><a href="/">Return to Main Menu</a></p>', 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
