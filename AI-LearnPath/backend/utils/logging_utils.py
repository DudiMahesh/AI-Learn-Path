import json
import logging
import uuid
from datetime import datetime, timezone
from flask import g, request


class StructuredFormatter(logging.Formatter):
    """JSON structured log formatter with request_id support."""

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        try:
            if hasattr(g, "request_id"):
                payload["request_id"] = g.request_id
            if request:
                payload["method"] = request.method
                payload["path"] = request.path
        except RuntimeError:
            pass
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def init_request_logging(app):
    """Attach request IDs and structured logging to a Flask app."""
    handler = logging.StreamHandler()
    handler.setFormatter(StructuredFormatter())
    if not app.logger.handlers:
        app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    @app.before_request
    def _assign_request_id():
        g.request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())[:12]

    @app.after_request
    def _attach_request_id(response):
        req_id = getattr(g, "request_id", None)
        if req_id:
            response.headers["X-Request-ID"] = req_id
        return response
