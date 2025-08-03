from flask import Flask, request, jsonify, redirect
from app.utils import generate_short_code, is_valid_url
from app.models import store

app = Flask(__name__)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in request body"}), 400

    original_url = data['url']
    if not is_valid_url(original_url):
        return jsonify({"error": "Invalid URL"}), 400

    # Retry if generated code already exists (unlikely, but possible)
    for _ in range(5):
        short_code = generate_short_code()
        if not store.get_url(short_code):
            break
    else:
        return jsonify({"error": "Failed to generate unique short code"}), 500

    store.create_short_url(short_code, original_url)
    return jsonify({
        "short_code": short_code,
        "short_url": f"http://localhost:5000/{short_code}"
    }), 201

@app.route('/<short_code>')
def redirect_short_url(short_code):
    entry = store.get_url(short_code)
    if not entry:
        return jsonify({"error": "Short code not found"}), 404

    store.increment_clicks(short_code)
    return redirect(entry['url'], code=302)

@app.route('/api/stats/<short_code>')
def get_stats(short_code):
    stats = store.get_stats(short_code)
    if not stats:
        return jsonify({"error": "Short code not found"}), 404
    return jsonify(stats)
