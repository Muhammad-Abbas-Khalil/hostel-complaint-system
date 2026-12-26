"""Application factory for the Hostel Complaint & Maintenance System."""
import os
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request, session

from . import admin, auth, complaints, dashboard, db
from .constants import CATEGORIES, PRIORITIES, STATUSES


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)

    # Every setting comes from an environment variable, so no secret is
    # ever written in the code or pushed to GitHub.
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get("DATABASE_PATH")
        or os.path.join(app.instance_path, "hostel.db"),
        ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME", "").strip().lower(),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", ""),
        SEED_SAMPLE_DATA=os.environ.get("SEED_SAMPLE_DATA", "false").lower() == "true",
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    folder = os.path.dirname(app.config["DATABASE"])
    if folder:
        os.makedirs(folder, exist_ok=True)

    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.init_db()

    @app.before_request
    def check_csrf_token():
        """Reject form posts that did not come from our own pages."""
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            sent = request.form.get("csrf_token", "")
            if not expected or not secrets.compare_digest(
                expected.encode(), sent.encode()
            ):
                abort(400, "This form has expired. Go back, refresh and try again.")

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return session["csrf_token"]

    @app.context_processor
    def template_values():
        return {
            "csrf_token": csrf_token,
            "app_version": os.environ.get("APP_VERSION", "local"),
            "CATEGORIES": CATEGORIES,
            "PRIORITIES": PRIORITIES,
            "STATUSES": STATUSES,
        }

    app.register_blueprint(auth.bp)
    app.register_blueprint(complaints.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(dashboard.bp)

    @app.get("/health")
    def health():
        """Used by the pipelines to check that the app is running."""
        db.get_db().execute("SELECT 1")
        return {"status": "ok", "version": os.environ.get("APP_VERSION", "local")}

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def show_error(error):
        return render_template("error.html", error=error), error.code

    return app
