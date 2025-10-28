from flask import Flask
from config.config import Config
from database.db import db, migrate
from routes.auth_routes import auth_bp
from routes.ats_routes import ats_bp
# inside create_app registration area:
app.register_blueprint(ats_bp, url_prefix="/ats")
from routes.onboarding_routes import onboard_bp
# in create_app:
app.register_blueprint(onboard_bp, url_prefix="/onboard")
from routes.performance_routes import perf_bp

def create_app():
    app = Flask(__name__, ...)
    # existing init
    app.register_blueprint(perf_bp, url_prefix="/perf")
    ...
from routes.analytics_routes import analytics_bp
app.register_blueprint(analytics_bp, url_prefix="/analytics")
from routes.admin_routes import admin_bp
app.register_blueprint(admin_bp)
# or with prefix: app.register_blueprint(admin_bp, url_prefix="/admin")
# in create_app() after app init:
from time import time
from utils.audit import log_api_request

@app.before_request
def _start_timer():
    request._start_time = time()

@app.after_request
def _log_api(response):
    try:
        latency = (time() - getattr(request, "_start_time", time())) * 1000.0
        actor = None
        try:
            from utils.jwt_utils import decode_jwt_from_session
            data = decode_jwt_from_session()
            actor = data.get("user_id") if data else None
        except Exception:
            pass
        from utils.audit import log_api_request
        # safe small bodies; avoid logging huge payloads
        req_body = None
        try:
            if request.is_json:
                req_body = request.get_json(silent=True)
            else:
                req_body = dict(request.values)
        except Exception:
            req_body = None
        resp_body = None
        try:
            resp_body = response.get_data(as_text=True)[:2000]
        except Exception:
            resp_body = None
        log_api_request(path=request.path, method=request.method, status_code=response.status_code,
                        request_body=req_body, response_body=resp_body, latency_ms=latency, actor_id=actor)
    except Exception:
        current_app.logger.exception("Failed to log API call")
    return response

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")

    # Simple default route
    @app.route("/")
    def index():
        return "AI HR App — Authentication Module (visit /auth/register or /auth/login)"
# 1 update 
# ... existing imports
from routes.resume_routes import resume_bp

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(resume_bp, url_prefix="/resume")    # <-- add this

    # default route...
    return app
# add import
from routes.interview_routes import interview_bp

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(resume_bp, url_prefix="/resume")
    app.register_blueprint(interview_bp, url_prefix="/interview")   # <-- add this

    return app

    return app
