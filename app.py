
import os
from flask import Flask, render_template
from models import db
from reservations import reservations_bp

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "development-secret"
)

DB_PATH = os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "reservations.db")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + DB_PATH
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(reservations_bp)


@app.route("/")
def index():
    # Main menu
    admin_ready = any(r.rule == "/admin/login" for r in app.url_map.iter_rules())
    return render_template("index.html", admin_ready=admin_ready)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
