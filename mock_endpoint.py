from flask import Blueprint, jsonify, request

mock_endpoint = Blueprint("mock_endpoint", __name__)

# This is deliberately simulated state. It does not control a real website.
MOCK_STATE = {"status": "UP"}

@mock_endpoint.get("/mock/health")
def health_check():
    if MOCK_STATE["status"] == "UP":
        return jsonify({
            "service": "Local Mock Website",
            "status": "UP",
            "message": "The simulated website is responding normally."
        }), 200

    return jsonify({
        "service": "Local Mock Website",
        "status": "DOWN",
        "message": "The simulated website is currently unavailable."
    }), 503

@mock_endpoint.post("/mock/control")
def control_mock():
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in ("UP", "DOWN"):
        return jsonify({"error": "status must be UP or DOWN"}), 400

    MOCK_STATE["status"] = new_status
    return jsonify({"message": f"Mock website status changed to {new_status}.",
                    "status": MOCK_STATE["status"]})
