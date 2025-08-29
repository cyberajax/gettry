from flask import Flask, request, session, render_template, jsonify
from datetime import datetime
import json
import user_agents
import os

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "replace-with-a-secure-random-key"  # change for real use

LOG_FILE = "logs.txt"

def append_log(entry: dict):
    # ensure log directory exists (not required here but safe)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def get_client_ip():
    # respect X-Forwarded-For if behind proxy; otherwise remote_addr
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        # Could be comma-separated list
        return xff.split(",")[0].strip()
    return request.remote_addr

@app.before_request
def log_request_metadata():
    try:
        ip = get_client_ip()
        port = request.environ.get('REMOTE_PORT')
        method = request.method
        path = request.path
        query = request.query_string.decode(errors="ignore")
        referer = request.headers.get('Referer') or None
        ua_string = request.headers.get('User-Agent') or ""
        ua = user_agents.parse(ua_string)
        language = request.headers.get('Accept-Language')
        encoding = request.headers.get('Accept-Encoding')
        cookies = {k: request.cookies.get(k) for k in request.cookies.keys()}
        headers = {k: v for k, v in request.headers.items()}

        # session id (creates session cookie if none)
        if 'visitor_id' not in session:
            session['visitor_id'] = f"v-{int(datetime.utcnow().timestamp()*1000)}"

        log_entry = {
            "type": "pageview",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "ip": ip,
            "port": port,
            "method": method,
            "path": path,
            "query": query,
            "referer": referer,
            "user_agent_raw": ua_string,
            "ua_parsed": {
                "browser": ua.browser.family,
                "browser_version": ua.browser.version_string,
                "os": ua.os.family,
                "os_version": ua.os.version_string,
                "device": ua.device.family,
                "is_mobile": ua.is_mobile,
                "is_tablet": ua.is_tablet,
                "is_pc": ua.is_pc,
                "is_bot": ua.is_bot,
            },
            "language": language,
            "encoding": encoding,
            "cookies": cookies,
            "headers": headers,  # be mindful of size
            "session_id": session.get('visitor_id')
        }

        append_log(log_entry)
    except Exception as e:
        # Never fail the request just because logging failed.
        print("Logging error:", e)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

# API endpoint for "join" form
@app.route("/api/join", methods=["POST"])
def api_join():
    try:
        data = request.json or {}
        # log form submission along with metadata
        entry = {
            "type": "form_submission",
            "form": "join",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "data": data,
            "ip": get_client_ip(),
            "session_id": session.get('visitor_id')
        }
        append_log(entry)
        return jsonify({"status": "ok"}), 200
    except Exception as e:
        return jsonify({"status": "error", "err": str(e)}), 500

# Generic tracking endpoint for JS events (clicks, CTA)
@app.route("/api/track", methods=["POST"])
def api_track():
    try:
        payload = request.json or {}
        entry = {
            "type": "event",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event": payload,
            "ip": get_client_ip(),
            "session_id": session.get('visitor_id')
        }
        append_log(entry)
        return jsonify({"status": "ok"}), 200
    except Exception as e:
        return jsonify({"status": "error", "err": str(e)}), 500

if __name__ == "__main__":
    # recommended for testing only; for production use a proper WSGI server
    app.run(host="0.0.0.0", port=5000, debug=True)
