
import os
from flask import Flask
from models import db
from reservations import reservations_bp

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "development-secret"
)
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(BASE_DIR, "reservations.db")
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(reservations_bp)


@app.route("/")
def index():
    return '<h1>Trip Reservation System</h1><a href="/reserve">Reserve a Seat</a>'


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
