import logging
import os
import tempfile
import click
from flask import Flask, jsonify, send_from_directory
from werkzeug.exceptions import HTTPException

from app.config import config_by_name
from app.extensions import cors, db, jwt, migrate
from app.models import User, UserRole
from app.routes.admin import admin_bp
from app.routes.assistant import ai_bp
from app.routes.auth import auth_bp
from app.routes.communication import comm_bp
from app.routes.customer import customer_bp
from app.routes.docs import docs_bp
from app.routes.public import public_bp
from app.routes.vendor import vendor_bp
from app.utils.security import hash_password, validate_password_strength


def create_app(config_name=None):
    if not config_name:
        config_name = os.environ.get("FLASK_ENV", "development")

    instance_path = os.path.join(tempfile.gettempdir(), "instance") if os.environ.get("VERCEL") else None
    app = Flask(__name__, instance_relative_config=True, instance_path=instance_path)
    cfg = config_by_name.get(config_name, config_by_name["development"])
    app.config.from_object(cfg)

    if os.environ.get("VERCEL") and not os.environ.get("UPLOAD_FOLDER"):
        app.config["UPLOAD_FOLDER"] = os.path.join(tempfile.gettempdir(), "uploads")

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    logging.basicConfig(
        level=logging.INFO if not app.debug else logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(vendor_bp)
    app.register_blueprint(comm_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(docs_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "EVENT EASE API"})

    @app.get("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return jsonify({"error": err.description, "code": err.name}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        app.logger.exception("Unhandled exception: %s", err)
        return jsonify({"error": "An unexpected internal error occurred."}), 500

    @app.cli.command("create-admin")
    @click.option("--email", envvar="ADMIN_EMAIL", prompt=True)
    @click.option("--password", envvar="ADMIN_PASSWORD", prompt=True, hide_input=True, confirmation_prompt=True)
    @click.option("--mobile", default="9999999999")
    def create_admin_cmd(email, password, mobile):
        """Securely create an initial ADMIN account via CLI or env vars."""
        email_norm = email.strip().lower()
        if User.query.filter_by(email=email_norm).first():
            click.echo(f"User {email_norm} already exists.")
            return
        err = validate_password_strength(password)
        if err:
            click.echo(f"Error: {err}")
            return
        admin = User(
            email=email_norm,
            mobile=mobile,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_email_verified=True,
            is_active=True,
        )
        db.session.add(admin)
        db.session.commit()
        click.echo(f"Admin account created for {email_norm}.")

    return app
