import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
FRONTEND_DIST = os.path.join(ROOT_DIR, "frontend", "dist")

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("FLASK_ENV", "production")

from flask import send_from_directory  # noqa: E402
from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import ServiceCategory  # noqa: E402
from seed import seed_database  # noqa: E402

app = create_app("production")

with app.app_context():
    db.create_all()
    if ServiceCategory.query.count() == 0:
        seed_database()


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_spa(path):
    if path.startswith("api/") or path.startswith("uploads/"):
        return {"error": "Not found"}, 404
    if os.path.isdir(FRONTEND_DIST):
        target = os.path.join(FRONTEND_DIST, path)
        if path and os.path.isfile(target):
            return send_from_directory(FRONTEND_DIST, path)
        return send_from_directory(FRONTEND_DIST, "index.html")
    return {"status": "ok", "service": "EVENT EASE API"}, 200
