import os
import json
from flask import Flask, render_template, request, jsonify
from guest_generator import AccountGenerator

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True) or {}
    count = int(data.get("count", 1))
    region = str(data.get("region", "BD")).upper()
    prefix = str(data.get("prefix", "ᴀʙɪʀ")).strip()
    active_mode = bool(data.get("active_mode", True))
    bio = str(data.get("bio", "")).strip() or None
    clan_id = str(data.get("clan_id", "")).strip() or None

    live_logs = []

    def log_callback(msg):
        live_logs.append(str(msg))

    try:
        accounts = AccountGenerator.generate_batch(
            count=count,
            region=region,
            prefix=prefix,
            active_mode=active_mode,
            callback=log_callback,
            bio=bio,
            clan_id=clan_id,
        )
        return jsonify({
            "success": True,
            "logs": live_logs,
            "accounts": accounts,
            "last_error": AccountGenerator.last_error,
            "rate_limited": AccountGenerator.last_rate_limited
        })
    except Exception as e:
        live_logs.append(f"[CRITICAL ERROR] {str(e)}")
        return jsonify({
            "success": False,
            "logs": live_logs,
            "accounts": [],
            "last_error": str(e)
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
