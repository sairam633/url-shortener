from flask import Blueprint, request, jsonify, redirect
from .storage import storage
from .utils import generate_short_code, is_valid_url

bp = Blueprint('routes', __name__)

@bp.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json()
    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' in request"}), 400

    original_url = data["url"]
    if not is_valid_url(original_url):
        return jsonify({"error": "Invalid URL"}), 400

    # Generate a unique short code
    for _ in range(5):  # limit retries
        code = generate_short_code()
        if not storage.exists(code):
            break
    else:
        return jsonify({"error": "Failed to generate unique short code"}), 500

    storage.save(code, original_url)
    short_url = f"{request.host_url.rstrip('/')}/{code}"

    return jsonify({
        "short_code": code,
        "short_url": short_url
    }), 201


@bp.route("/<string:code>", methods=["GET"])
def redirect_to_url(code):
    record = storage.get(code)
    if not record:
        return jsonify({"error": "Short code not found"}), 404

    storage.increment_click(code)
    return redirect(record["url"], code=302)


@bp.route("/api/stats/<string:code>", methods=["GET"])
def get_stats(code):
    record = storage.get(code)
    if not record:
        return jsonify({"error": "Short code not found"}), 404

    return jsonify({
        "url": record["url"],
        "clicks": record["clicks"],
        "created_at": record["created_at"]
    }), 200
