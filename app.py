from flask import Flask, jsonify, render_template, request, send_file
from pathlib import Path
from monitor import UptimeMonitor
from mock_endpoint import mock_endpoint
import os

BASE_DIR = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT",5000))
LOG_FILE = BASE_DIR / "logs" / "uptime_logs.csv"

app = Flask(__name__)
app.register_blueprint(mock_endpoint)

monitor = UptimeMonitor(
    endpoint_url=f"http://127.0.0.1:{PORT}/mock/health",
    log_path=LOG_FILE,
    max_retries=3,
    timeout_seconds=2,
)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/check")
def run_check():
    result = monitor.check_once()
    return jsonify(result)

@app.get("/api/status")
def status():
    return jsonify(monitor.get_dashboard_data())

@app.post("/api/test-event")
def test_event():
    # This route lets you demonstrate validation using synthetic events.
    event = request.get_json(silent=True)
    result = monitor.process_event(event)
    return jsonify(result), (200 if result.get("accepted") else 400)

@app.post("/api/alerts/<alert_id>/<decision>")
def decide_alert(alert_id, decision):
    if decision not in ("approve", "reject"):
        return jsonify({"error": "Decision must be approve or reject."}), 400
    result = monitor.decide_alert(alert_id, decision)
    return jsonify(result), (200 if result.get("success") else 404)

@app.get("/api/logs/download")
def download_logs():
    if not LOG_FILE.exists():
        return jsonify({"error": "No log file has been created yet."}), 404
    return send_file(LOG_FILE, as_attachment=True, download_name="uptime_logs.csv")

if __name__ == "__main__":
    print("Website Uptime Automation is starting.")
    print("Open http://127.0.0.1:5000 in your browser.")
    app.run(host="0.0.0.0", port=PORT, debug=False)
