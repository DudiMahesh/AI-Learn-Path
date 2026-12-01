import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from sqlalchemy import text
from models import db
from config.settings import Config
from utils.logging_utils import init_request_logging


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    init_request_logging(app)

    cors_env = os.getenv("CORS_ORIGINS", "")
    flask_env = app.config.get("FLASK_ENV", "production")
    default_dev_origins = [
        "http://localhost:3000", "http://localhost:3001", "http://localhost:5173",
        "http://127.0.0.1:3000", "http://127.0.0.1:3001"
    ]
    if cors_env.strip() == "*" and flask_env != "production":
        allowed_origins = "*"
    else:
        extra_origins = [o.strip() for o in cors_env.split(",") if o.strip() and o.strip() != "*"]
        if flask_env == "production" and extra_origins:
            allowed_origins = extra_origins
        elif cors_env.strip() == "*":
            app.logger.warning("CORS_ORIGINS='*' in production; set CORS_ORIGINS to your Vercel domain.")
            allowed_origins = "*"
        else:
            allowed_origins = list(dict.fromkeys(default_dev_origins + extra_origins))

    CORS(app,
         origins=allowed_origins,
         supports_credentials=(allowed_origins != "*"),
         allow_headers=["Content-Type", "Authorization", "X-Request-ID"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def _jwt_missing(err):
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    @jwt.invalid_token_loader
    def _jwt_invalid(err):
        return jsonify({"success": False, "message": "Invalid token"}), 401

    @jwt.expired_token_loader
    def _jwt_expired(jwt_header, jwt_payload):
        return jsonify({"success": False, "message": "Token has expired"}), 401

    # Pre-flight check database reachability before initializing SQLAlchemy
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if 'neon.tech' in db_uri or 'postgres' in db_uri:
        try:
            import socket, urllib.parse
            parsed = urllib.parse.urlparse(db_uri)
            if parsed.hostname:
                socket.gethostbyname(parsed.hostname)
        except Exception as dns_err:
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ailearnpath.db')
            app.logger.warning(f"Remote database DNS unreachable ({dns_err}). Using local SQLite: {db_path}")
            app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
            app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {}

    db.init_app(app)

    from routes.auth import auth_bp
    from routes.profile import profile_bp
    from routes.dashboard import dashboard_bp
    from routes.assessment import assessment_bp
    from routes.learning_path import learning_path_bp
    from routes.courses import courses_bp
    from routes.recommendations import recommendations_bp
    from routes.progress import progress_bp
    from routes.rag import rag_bp
    from routes.admin import admin_bp
    from routes.what_if import what_if_bp
    from routes.search import search_bp
    from routes.visual import visual_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(assessment_bp, url_prefix='/api/assessment')
    app.register_blueprint(learning_path_bp, url_prefix='/api/learning-path')
    app.register_blueprint(courses_bp, url_prefix='/api')
    app.register_blueprint(recommendations_bp, url_prefix='/api')
    app.register_blueprint(progress_bp, url_prefix='/api')
    app.register_blueprint(rag_bp, url_prefix='/api/rag')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(what_if_bp, url_prefix='/api/what-if')
    app.register_blueprint(search_bp, url_prefix='/api/search')
    app.register_blueprint(visual_bp, url_prefix='/api/visual')

    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            app.logger.warning(f"Primary database initialization failed: {e}")
            try:
                db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ailearnpath.db')
                app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
                app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {}
                db.engine.dispose()
                db.init_app(app)
                db.create_all()
            except Exception as e2:
                app.logger.warning(f"SQLite fallback initialization notice: {e2}")

    # Optional non-blocking startup check of LLM_MODEL via GET /v1/models (never generates tokens)
    if not app.config.get('TESTING') and app.config.get('XAI_API_KEY') and app.config.get('LLM_PROVIDER') in ('xai', 'grok'):
        try:
            from rag.llm.grok_llm import XaiLLMProvider
            xai = XaiLLMProvider(api_key=app.config['XAI_API_KEY'], model=app.config.get('LLM_MODEL'))
            app.config['LLM_MODEL_STATUS'] = xai.check_model_available()
        except Exception as exc:
            app.logger.warning(f"Startup LLM model check skipped: {exc}")

    @app.after_request
    def _security_headers(response):
        from flask import request
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith("/api/auth"):
            response.headers["Cache-Control"] = "no-store"
            response.headers["Pragma"] = "no-cache"
        return response

    @app.route('/api/health', methods=['GET'])
    def health_check():
        db_ok = False
        try:
            db.session.execute(text("SELECT 1"))
            db_ok = True
        except Exception:
            db_ok = False

        vector_status = {"ok": False, "total_chunks": 0}
        try:
            from rag.vectorstore.chroma_store import ChromaVectorStore
            vs = ChromaVectorStore()
            stats = vs.get_collection_stats()
            vector_status = {"ok": True, "total_chunks": stats.get("total_chunks", 0)}
        except Exception as exc:
            vector_status = {"ok": False, "error": str(exc)}

        llm_key = bool(app.config.get('XAI_API_KEY') or app.config.get('GROQ_API_KEY') or app.config.get('LLM_API_KEY'))
        model_info = app.config.get('LLM_MODEL_STATUS', {"model": app.config.get('LLM_MODEL'), "checked": False})

        return jsonify({
            "status": "ok" if db_ok else "degraded",
            "message": "API is running",
            "checks": {
                "database": {"ok": db_ok},
                "vector_store": vector_status,
                "llm": {
                    "provider": app.config.get('LLM_PROVIDER'),
                    "key_configured": llm_key,
                    "model": model_info.get("model"),
                    "model_available": model_info.get("available"),
                },
            },
        })

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"success": False, "message": "Bad request"}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"success": False, "message": "Forbidden"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "Not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "message": "Method not allowed"}), 405

    @app.errorhandler(429)
    def too_many_requests(e):
        return jsonify({"success": False, "message": "Too many requests"}), 429

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "message": "Internal server error"}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=app.config.get('FLASK_DEBUG', False))
