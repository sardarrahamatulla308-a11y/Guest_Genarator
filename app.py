import os
import sys
import io
import traceback
from flask import Flask, render_template, request, jsonify
from guest_generator import AccountGenerator, get_cooldown_status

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

    # Capture any stdout/print output from guest_generator.py
    old_stdout = sys.stdout
    captured_out = io.StringIO()
    sys.stdout = captured_out

    try:
        status_before = get_cooldown_status()
        live_logs.append(f"[STATUS] Proxies loaded: {status_before.get('proxies', 0)} | Cooldown: {status_before.get('remaining', 0)}s")

        accounts = AccountGenerator.generate_batch(
            count=count,
            region=region,
            prefix=prefix,
            active_mode=active_mode,
            callback=log_callback,
            bio=bio,
            clan_id=clan_id,
        )

        printed = captured_out.getvalue().strip()
        if printed:
            live_logs.append("--- STDOUT ---")
            live_logs.extend(printed.splitlines())

        if AccountGenerator.last_error:
            live_logs.append(f"[LAST ERROR] {AccountGenerator.last_error}")

        return jsonify({
            "success": True,
            "logs": live_logs,
            "accounts": accounts,
            "last_error": AccountGenerator.last_error,
            "rate_limited": AccountGenerator.last_rate_limited
        })
    except Exception as e:
        printed = captured_out.getvalue().strip()
        if printed:
            live_logs.extend(printed.splitlines())
        live_logs.append(f"[EXCEPTION] {str(e)}")
        live_logs.append(traceback.format_exc())
        return jsonify({
            "success": False,
            "logs": live_logs,
            "accounts": [],
            "last_error": str(e)
        }), 500
    finally:
        sys.stdout = old_stdout

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
    
