"""Point the app at a temporary copy of reservations.db before it is imported."""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

_tmp = tempfile.mkdtemp()
_db = os.path.join(_tmp, "reservations.db")
shutil.copy(os.path.join(ROOT, "reservations.db"), _db)
os.environ["DATABASE_PATH"] = _db

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db():
    """Reset the temporary database to the provided data before every test."""
    shutil.copy(os.path.join(ROOT, "reservations.db"), _db)
    from app import app
    from models import db
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    yield


@pytest.fixture()
def client():
    from app import app
    app.config["TESTING"] = True
    return app.test_client()
