"""
Minimal Flask app used as the deployable workload for the
zero-trust DevSecOps pipeline demo.

Security notes:
- No secrets are hardcoded; everything sensitive comes from environment
  variables, which in production would be injected via AWS Secrets Manager
  or SSM Parameter Store (never committed to the repo).
- Debug mode is explicitly disabled and controlled by an env var so it
  can never accidentally ship "on" to production.
- Runs under Gunicorn in the container (see Dockerfile), not Flask's
  built-in dev server.
"""

import os
import logging

from flask import Flask, jsonify

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APP_ENV = os.environ.get("APP_ENV", "development")
APP_VERSION = os.environ.get("APP_VERSION", "0.1.0")


@app.route("/")
def index():
    return jsonify(
        {
            "service": "zero-trust-devsecops-pipeline",
            "status": "ok",
            "environment": APP_ENV,
            "version": APP_VERSION,
        }
    )


@app.route("/healthz")
def healthz():
    """Liveness/readiness endpoint used by the container healthcheck
    and by Kubernetes/ELB health checks in a real deployment."""
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    # Local dev only. Production uses Gunicorn (see Dockerfile CMD).
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)

