import csv
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import requests


class UptimeMonitor:
    """Polls a local mock endpoint and processes its result through a workflow."""

    def __init__(self, endpoint_url, log_path, max_retries=3, timeout_seconds=2):
        self.endpoint_url = endpoint_url
        self.log_path = Path(log_path)
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self.incident_active = False
        self.alerts = []
        self.last_status = "UNKNOWN"
        self.last_check = None
        self.last_error = None
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_log_file()

    def _ensure_log_file(self):
        if not self.log_path.exists():
            with self.log_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["timestamp_utc", "event", "status", "details"])

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def _log(self, event, status, details):
        # Avoid logging credentials or secret values. Only safe summary text is stored.
        safe_details = str(details).replace("\n", " ")[:500]
        with self.log_path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow([self._now(), event, status, safe_details])

    def check_once(self):
        """Trigger -> poll local endpoint with a bounded number of attempts."""
        response_data = None
        response_code = None
        error_message = None
        attempts_used = 0

        for attempt in range(1, self.max_retries + 1):
            attempts_used = attempt
            try:
                response = requests.get(self.endpoint_url, timeout=self.timeout_seconds)
                response_code = response.status_code
                response_data = response.json() if response.content else {}
                # A 5xx response is treated as a failed attempt; retries are bounded.
                if response.status_code >= 500 and attempt < self.max_retries:
                    time.sleep(0.2)
                    continue
                break
            except (requests.RequestException, ValueError) as exc:
                error_message = type(exc).__name__
                if attempt < self.max_retries:
                    time.sleep(0.2)

        if response_code is None:
            response_code = 0
            response_data = {"message": "No valid response received."}
        response_time = None
        event = {
            "endpoint": self.endpoint_url,
            "status_code": response_code,
            "response_time": response_time,
            "timestamp": self._now(),
            "attempts": attempts_used,
            "response_message": response_data.get("message", ""),
            "error": error_message,
        }
        result = self.process_event(event)
        result["attempts"] = attempts_used
        result["response_code"] = response_code
        return result

    def process_event(self, event):
        """Validation -> transformation -> decision -> logged output."""
        # 1. VALIDATION
        if not isinstance(event, dict):
            self._log("VALIDATION_REJECTED", "INVALID", "Event must be a JSON object.")
            return {"accepted": False, "message": "Invalid event: expected a JSON object."}

        required = ("endpoint", "status_code", "response_time", "timestamp")
        missing = [field for field in required if field not in event]
        if missing:
            self._log("VALIDATION_REJECTED", "INVALID", f"Missing fields: {', '.join(missing)}")
            return {"accepted": False, "message": f"Invalid event. Missing fields: {', '.join(missing)}"}

        if not isinstance(event["endpoint"], str) or not event["endpoint"].strip():
            return self._reject("endpoint must be a non-empty string.")
        if not isinstance(event["status_code"], int) or isinstance(event["status_code"], bool):
            return self._reject("status_code must be an integer.")
        if event["response_time"] is not None and (
            not isinstance(event["response_time"], (int, float)) or event["response_time"] < 0
        ):
            return self._reject("response_time must be a non-negative number or null.")
        if not isinstance(event["timestamp"], str):
            return self._reject("timestamp must be a string.")

        # 2. TRANSFORMATION
        status = "UP" if event["status_code"] == 200 else "DOWN"
        self.last_check = event["timestamp"]
        self.last_error = event.get("error")

        # 3. DECISION + DEDUPLICATION
        message = ""
        alert_created = False
        if status == "DOWN":
            if not self.incident_active:
                alert = {
                    "id": uuid.uuid4().hex[:8],
                    "status": "PENDING_APPROVAL",
                    "message": f"Website failure detected at {event['timestamp']}.",
                    "created_at": event["timestamp"],
                }
                self.alerts.insert(0, alert)
                self.incident_active = True
                alert_created = True
                message = "New failure incident. Alert created and waiting for human approval."
                self._log("FAILURE_ALERT_CREATED", status, message)
            else:
                message = "Ongoing failure detected. Duplicate alert suppressed."
                self._log("DUPLICATE_SUPPRESSED", status, message)
        else:
            if self.incident_active:
                self.incident_active = False
                message = "Website recovered. Incident closed."
                self._log("RECOVERY", status, message)
            else:
                message = "Website is healthy."
                self._log("HEALTH_CHECK", status, message)

        self.last_status = status
        return {
            "accepted": True,
            "website_status": status,
            "alert_created": alert_created,
            "message": message,
            "last_check": self.last_check,
        }

    def _reject(self, message):
        self._log("VALIDATION_REJECTED", "INVALID", message)
        return {"accepted": False, "message": f"Invalid event: {message}"}

    def decide_alert(self, alert_id, decision):
        for alert in self.alerts:
            if alert["id"] == alert_id and alert["status"] == "PENDING_APPROVAL":
                if decision == "approve":
                    # Mock connector only: this prints a simulated action; no email/API is contacted.
                    alert["status"] = "APPROVED_SIMULATED"
                    print(f"[MOCK CONNECTOR] Simulated notification: {alert['message']}")
                    self._log("HUMAN_APPROVED", self.last_status, "Mock notification simulated; no external action.")
                else:
                    alert["status"] = "REJECTED"
                    self._log("HUMAN_REJECTED", self.last_status, "Pending mock notification rejected.")
                return {"success": True, "alert": alert}
        return {"success": False, "message": "Pending alert not found."}

    def get_dashboard_data(self):
        recent_logs = []
        if self.log_path.exists():
            with self.log_path.open("r", newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
                recent_logs = list(reversed(rows[-30:]))
        return {
            "website_status": self.last_status,
            "last_check": self.last_check,
            "last_error": self.last_error,
            "alerts": self.alerts,
            "logs": recent_logs,
            "incident_active": self.incident_active,
        }
