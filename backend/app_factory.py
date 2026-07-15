"""
backend/app_factory.py
Flask application factory.
"""
from flask import Flask
from flask_cors import CORS
from backend.db import close_db
from backend.routes import papers_bp, search_bp, evaluate_bp


def create_app(test_config: dict | None = None) -> Flask:
    """
    Create and configure the Flask application.

    Parameters
    ----------
    test_config : dict, optional
        Override any config values (useful in unit tests).

    Returns
    -------
    Flask
        The configured application instance.
    """
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',          # change in production
    )

    if test_config is not None:
        app.config.update(test_config)

    # ── CORS ──────────────────────────────────────────────────────────────────
    # Allow the React dev server (Vite default: 5173) and any same-origin requests.
    CORS(app, resources={r'/api/*': {'origins': ['http://localhost:5173', 'http://127.0.0.1:5173']}})

    # ── Database teardown ─────────────────────────────────────────────────────
    app.teardown_appcontext(close_db)

    # ── Blueprints ────────────────────────────────────────────────────────────
    app.register_blueprint(papers_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(evaluate_bp)

    # ── Health-check ──────────────────────────────────────────────────────────
    @app.get('/api/health')
    def health():
        from flask import jsonify
        return jsonify({'status': 'ok'})

    return app
