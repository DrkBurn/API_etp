from functools import wraps

from flask import current_app, jsonify, request


def require_api_credentials(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        api_key = request.headers.get("X-API-KEY")
        api_secret = request.headers.get("X-API-SECRET")

        if not api_key or not api_secret:
            return jsonify({"error": "X-API-KEY and X-API-SECRET headers are required"}), 401

        valid_key = current_app.config["API_KEY"]
        valid_secret = current_app.config["API_SECRET"]

        if api_key != valid_key or api_secret != valid_secret:
            return jsonify({"error": "Invalid API credentials"}), 403

        return view_func(*args, **kwargs)

    return wrapper
