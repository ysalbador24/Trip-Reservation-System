
from flask import Blueprint, render_template
from seating import build_seating_chart, get_cost_matrix

reservations_bp = Blueprint("reservations", __name__)


@reservations_bp.route("/reserve", methods=["GET"])
def reserve():
    return render_template(
        "reserve.html",
        chart=build_seating_chart(),
        costs=get_cost_matrix()
    )
