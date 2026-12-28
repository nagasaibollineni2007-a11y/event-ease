import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("FLASK_ENV", "production")

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import ServiceCategory  # noqa: E402
from seed import seed_database  # noqa: E402

app = create_app("production")

with app.app_context():
    db.create_all()
    if ServiceCategory.query.count() == 0:
        seed_database()
